from flask import Flask, render_template, request, jsonify, send_file, Response
import os, threading, cv2, csv, time, base64, json
from openai import OpenAI
from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort

app = Flask(__name__)
#client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
os.makedirs("uploads", exist_ok=True)
os.makedirs("runs", exist_ok=True)

# Auto-detect GPU or fall back to CPU
import torch
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print(f"[INFO] Running on: {DEVICE}")

state = {
    "fps": 0, "active": 0, "total": 0,
    "switches": 0, "frame": 0, "total_frames": 0,
    "done": False, "accuracy": 0,
    "avg_confidence": 0, "lost_tracks": 0,
    "occlusion_events": 0, "events": [],
    "summary": [], "objects": []
}
frame_buffer = {"img": None}

COLORS = [
    (255,56,56),(255,157,151),(255,112,31),(255,178,29),
    (207,210,49),(72,249,10),(146,204,23),(61,219,134),
    (26,147,52),(0,212,187),(44,153,168),(0,194,255),
    (52,69,147),(100,115,255),(0,24,236),(132,56,255),
]

def color_for(tid):
    return COLORS[int(tid) % len(COLORS)]

def fmt_time(frame_idx, fps):
    secs = frame_idx / max(fps, 1)
    m, s = divmod(int(secs), 60)
    ms   = int((secs - int(secs)) * 10)
    return f"{m:02d}:{s:02d}.{ms}"

def run_tracker():
    global state
    state = {
        "fps":0,"active":0,"total":0,"switches":0,
        "frame":0,"total_frames":0,"done":False,
        "accuracy":0,"avg_confidence":0,"lost_tracks":0,
        "occlusion_events":0,"events":[],"summary":[],"objects":[]
    }

    model   = YOLO("best.pt")
    tracker = DeepSort(
        max_age=50, n_init=2,
        nms_max_overlap=0.7,
        max_cosine_distance=0.4,
        embedder="mobilenet",
        half=True if DEVICE=="cuda" else False,
        embedder_gpu=True if DEVICE=="cuda" else False,
    )

    cap   = cv2.VideoCapture("uploads/input.mp4")
    W     = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H     = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    FPS   = cap.get(cv2.CAP_PROP_FPS) or 30
    TOTAL = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    state["total_frames"] = TOTAL

    writer = cv2.VideoWriter(
        "runs/final_output.mp4",
        cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H)
    )

    csvfile    = open("runs/track_log.csv", "w", newline="")
    csv_writer = csv.writer(csvfile)
    csv_writer.writerow([
        "Frame Number","Object ID","Bounding Box X1",
        "Bounding Box Y1","Bounding Box X2","Bounding Box Y2",
        "Detection Confidence","Center X","Center Y"
    ])

    trails          = {}
    unique_ids      = set()
    prev_ids        = set()
    id_switches     = 0
    frame_idx       = 0
    fps_smooth      = 0.0
    t_prev          = time.time()
    conf_scores     = []
    peak_active     = 0
    occlusion_count = 0
    last_active     = 0
    lost_tracks     = 0

    # Per drum tracking info
    drum_info = {}

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_idx += 1

        results = model(frame, conf=0.30, device=DEVICE, verbose=False)[0]
        raw = []
        if results.boxes is not None:
            for box in results.boxes:
                x1,y1,x2,y2 = box.xyxy[0].tolist()
                conf = float(box.conf[0])
                cls  = int(box.cls[0])
                raw.append(([x1,y1,x2-x1,y2-y1], conf, cls))
                conf_scores.append(conf)

        tracks      = tracker.update_tracks(raw, frame=frame)
        current_ids = set()

        for track in tracks:
            if not track.is_confirmed():
                continue
            tid  = track.track_id
            ltrb = track.to_ltrb()
            x1 = max(0,int(ltrb[0])); y1 = max(0,int(ltrb[1]))
            x2 = min(W,int(ltrb[2])); y2 = min(H,int(ltrb[3]))
            cx = (x1+x2)//2; cy = (y1+y2)//2
            conf = track.det_conf or 0.0

            current_ids.add(tid)
            unique_ids.add(tid)

            # New drum
            if tid not in trails:
                trails[tid] = []
                drum_info[tid] = {
                    "id": tid,
                    "status": "Tracked",
                    "confidence": round(conf, 2),
                    "first_seen": fmt_time(frame_idx, FPS),
                    "last_seen": fmt_time(frame_idx, FPS),
                    "frames_visible": 0,
                    "direction": "L→R",
                    "positions": []
                }
                state["events"].append({
                    "time": fmt_time(frame_idx, FPS),
                    "msg": f"New barrel detected (ID: {tid})",
                    "type": "new"
                })

            # Update drum info
            drum_info[tid]["last_seen"]     = fmt_time(frame_idx, FPS)
            drum_info[tid]["frames_visible"] += 1
            drum_info[tid]["confidence"]    = round(conf, 2)
            drum_info[tid]["positions"].append(cx)

            # Direction
            positions = drum_info[tid]["positions"]
            if len(positions) > 5:
                if positions[-1] > positions[0]:
                    drum_info[tid]["direction"] = "L→R"
                else:
                    drum_info[tid]["direction"] = "R→L"

            trails[tid].append((cx,cy))
            if len(trails[tid]) > 90:
                trails[tid].pop(0)

            # Low confidence warning
            if conf < 0.4:
                state["events"].append({
                    "time": fmt_time(frame_idx, FPS),
                    "msg": f"Low confidence warning on ID {tid} ({conf:.2f})",
                    "type": "warn"
                })

            color = color_for(tid)
            for i in range(1, len(trails[tid])):
                alpha = i / len(trails[tid])
                cv2.line(frame, trails[tid][i-1], trails[tid][i],
                         color, max(1,int(4*alpha)), cv2.LINE_AA)
            cv2.rectangle(frame,(x1,y1),(x2,y2),color,2,cv2.LINE_AA)
            font = cv2.FONT_HERSHEY_SIMPLEX
            (tw,th),_ = cv2.getTextSize(f"ID:{tid}", font, 0.6, 2)
            cv2.rectangle(frame,(x1,y1-th-10),(x1+tw+8,y1),color,-1)
            cv2.putText(frame,f"ID:{tid} {conf:.2f}",
                        (x1+4,y1-4),font,0.6,(255,255,255),2,cv2.LINE_AA)
            csv_writer.writerow(
                [frame_idx,tid,x1,y1,x2,y2,f"{conf:.3f}",cx,cy])

        # Peak active
        if len(current_ids) > peak_active:
            peak_active = len(current_ids)

        # Occlusion detection
        if len(current_ids) < last_active - 1:
            occlusion_count += 1
            state["events"].append({
                "time": fmt_time(frame_idx, FPS),
                "msg": f"Occlusion detected — barrel temporarily hidden",
                "type": "warn"
            })

        # Lost tracks
        gone = prev_ids - current_ids
        if gone:
            lost_tracks += len(gone)

        last_active = len(current_ids)
        arrived     = current_ids - prev_ids
        id_switches += min(len(gone), len(arrived))
        prev_ids     = current_ids.copy()

        t_now      = time.time()
        fps_smooth = 0.9*fps_smooth + 0.1*(1.0/max(t_now-t_prev,1e-6))
        t_prev     = t_now

        avg_conf = round(
            (sum(conf_scores)/max(len(conf_scores),1))*100, 1)
        accuracy = max(0, round(
            100 - (id_switches / max(len(unique_ids),1)) * 100))

        overlay = frame.copy()
        cv2.rectangle(overlay,(0,0),(265,160),(0,0,0),-1)
        cv2.addWeighted(overlay,0.45,frame,0.55,0,frame)
        for i,line in enumerate([
            f"Frame      : {frame_idx}/{TOTAL}",
            f"FPS        : {fps_smooth:.1f}",
            f"Active     : {len(current_ids)}",
            f"Total IDs  : {len(unique_ids)}",
            f"ID switches: {id_switches}",
        ]):
            cv2.putText(frame,line,(10,28+i*28),
                        cv2.FONT_HERSHEY_SIMPLEX,0.62,(0,255,100),2,cv2.LINE_AA)

        writer.write(frame)
        _, buf = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
        frame_buffer["img"] = base64.b64encode(buf).decode("utf-8")

        # Clean drum_info for JSON (remove positions list)
        objects_clean = []
        for d in drum_info.values():
            obj = dict(d)
            obj.pop("positions", None)
            objects_clean.append(obj)

        state.update({
            "fps":           round(fps_smooth,1),
            "active":        len(current_ids),
            "total":         len(unique_ids),
            "switches":      id_switches,
            "frame":         frame_idx,
            "accuracy":      accuracy,
            "avg_confidence": avg_conf,
            "lost_tracks":   lost_tracks,
            "occlusion_events": occlusion_count,
            "objects":       objects_clean,
        })

    cap.release()
    writer.release()
    csvfile.close()

    avg_conf_final = round(sum(conf_scores)/max(len(conf_scores),1), 2)

    results_json = {
        "total_barrels":       len(unique_ids),
        "peak_simultaneous":   peak_active,
        "avg_confidence":      avg_conf_final,
        "id_switches":         id_switches,
        "occlusion_events":    occlusion_count,
        "lost_tracks":         lost_tracks,
        "frames_processed":    frame_idx,
        "accuracy":            accuracy,
        "objects":             objects_clean
    }
    with open("runs/results.json","w") as f:
        json.dump(results_json, f, indent=2)

    summary = [
        f"{len(unique_ids)} barrels were detected and counted successfully.",
        f"Peak simultaneous visibility was {peak_active} barrels.",
        f"Average detection confidence was {avg_conf_final}.",
    ]
    if id_switches == 0:
        summary.append("No ID switches occurred, indicating stable tracking.")
    else:
        summary.append(f"{id_switches} ID switch(es) detected during tracking.")
    if occlusion_count == 0:
        summary.append("No occlusion events detected.")
    else:
        summary.append(f"{occlusion_count} temporary occlusion event(s) detected.")
    summary.append(f"Estimated tracking accuracy: {accuracy}%.")
    summary.append("Tracking completed successfully.")

    state["events"].append({
        "time": fmt_time(frame_idx, FPS),
        "msg":  "Tracking completed",
        "type": "done"
    })
    state["summary"] = summary
    state["done"]    = True

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    if "video" not in request.files:
        return jsonify({"error": "No video found"}), 400
    request.files["video"].save("uploads/input.mp4")
    return jsonify({"message": "Upload successful!"})

@app.route("/process", methods=["POST"])
def process():
    t = threading.Thread(target=run_tracker)
    t.daemon = True
    t.start()
    return jsonify({"message": "Processing started!"})

@app.route("/stats")
def stats():
    return jsonify(state)

@app.route("/video_feed")
def video_feed():
    def generate():
        while not state["done"]:
            if frame_buffer["img"]:
                yield f"data: {frame_buffer['img']}\n\n"
            time.sleep(0.05)
        yield "data: done\n\n"
    return Response(generate(), mimetype="text/event-stream")

@app.route("/ask_ai", methods=["POST"])
def ask_ai():
    try:
        data = request.json
        question = data.get("question", "").strip().lower()

        if not question:
            return jsonify({"answer": "Please ask a question."})

        # Current tracking state
        total = state.get("total", 0)
        active = state.get("active", 0)
        switches = state.get("switches", 0)
        accuracy = state.get("accuracy", 0)
        avg_confidence = state.get("avg_confidence", 0)
        lost_tracks = state.get("lost_tracks", 0)
        occlusion_events = state.get("occlusion_events", 0)
        fps = state.get("fps", 0)
        frame = state.get("frame", 0)
        total_frames = state.get("total_frames", 0)
        summary = state.get("summary", [])
        objects = state.get("objects", [])

        # ==============================
        # TRY REAL OPENAI FIRST
        # ==============================
        try:
            # Only try OpenAI if API key exists
            if False:
                context = {
                    "total_barrels": total,
                    "active_barrels": active,
                    "id_switches": switches,
                    "accuracy_percent": accuracy,
                    "avg_confidence_percent": avg_confidence,
                    "lost_tracks": lost_tracks,
                    "occlusion_events": occlusion_events,
                    "fps": fps,
                    "frames_processed": frame,
                    "total_frames": total_frames,
                    "summary": summary,
                    "objects": objects
                }

                system_prompt = """
You are an AI assistant for an industrial computer vision dashboard that tracks oil barrels moving on a conveyor belt.
You are analyzing results from a YOLOv8 + DeepSORT tracking system.

Rules:
- Use ONLY the provided tracking data.
- Be concise, clear, and useful for a hackathon demo.
- Explain results in a professional but simple way.
- If asked for improvements, give practical suggestions.
- If data is missing, say so instead of inventing.
"""

                user_prompt = f"""
Tracking data:
{json.dumps(context, indent=2)}

User question:
{question}
"""

                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.4,
                    max_tokens=250
                )

                ai_answer = response.choices[0].message.content.strip()
                return jsonify({"answer": ai_answer})
        except Exception as api_error:
            print("OpenAI failed, using fallback:", api_error)

        # ==============================
        # FALLBACK LOCAL AI LOGIC
        # ==============================
        if "how many" in question or "count" in question or "total" in question:
            answer = f"The system counted {total} unique barrels in total, with {active} currently visible in the active frame."

        elif "accuracy" in question or "accurate" in question:
            answer = f"The current estimated tracking accuracy is {accuracy:.1f}%, with an average detection confidence of {avg_confidence:.1f}%."

        elif "switch" in question or "id" in question:
            answer = f"There were {switches} ID switches detected. Higher ID switches can indicate identity instability due to occlusions, overlap, or close barrel spacing."

        elif "confidence" in question:
            answer = f"The average detection confidence is {avg_confidence:.1f}%. Higher confidence suggests more reliable detections."

        elif "occlusion" in question or "overlap" in question:
            answer = f"The system detected {occlusion_events} occlusion-related events. Occlusions can make tracking more difficult and may increase ID switches or lost tracks."

        elif "lost" in question or "track loss" in question:
            answer = f"The tracker reported {lost_tracks} lost tracks during processing. This may happen when barrels leave the frame abruptly or are temporarily occluded."

        elif "fps" in question or "speed" in question or "performance" in question:
            answer = f"The current processing speed is {fps:.2f} FPS, which reflects the real-time performance of the detection and tracking pipeline."

        elif "improve" in question or "better" in question or "optimize" in question:
            answer = (
                "To improve performance, you can reduce occlusions between barrels, increase lighting consistency, "
                "fine-tune YOLO confidence thresholds, improve camera angle alignment, and tune DeepSORT parameters "
                "to reduce ID switches and lost tracks."
            )

        elif "summary" in question or "overview" in question or "executive" in question:
            if summary and len(summary) > 0:
                answer = "Here is a concise summary: " + " ".join(summary[:3])
            else:
                answer = (
                    f"The system processed {frame} out of {total_frames} frames, counted {total} barrels, "
                    f"achieved {accuracy:.1f}% estimated accuracy, and observed {switches} ID switches."
                )

        else:
            answer = (
                f"The system has counted {total} barrels with {accuracy:.1f}% estimated accuracy, "
                f"{avg_confidence:.1f}% average confidence, {switches} ID switches, "
                f"and {occlusion_events} occlusion events. "
                "You can ask about count, accuracy, ID switches, confidence, performance, or improvements."
            )

        return jsonify({"answer": answer})

    except Exception as e:
        print("ask_ai route error:", e)
        return jsonify({
            "answer": "AI is temporarily unavailable, but the dashboard data is still working."
        }), 500

@app.route("/download")
def download():
    return send_file("runs/final_output.mp4", as_attachment=True)

@app.route("/download_csv")
def download_csv():
    return send_file("runs/track_log.csv", as_attachment=True)

@app.route("/download_json")
def download_json():
    return send_file("runs/results.json", as_attachment=True)

if __name__ == "__main__":
    app.run(debug=False)