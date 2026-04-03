# tracker_v2.py — Final submission tracker
# YOLOv8 (custom) + DeepSORT + Re-ID + CSV logging

import cv2
import csv
import time
import os
import numpy as np
from ultralytics import YOLO    
from deep_sort_realtime.deepsort_tracker import DeepSort

# ── CONFIG ───────────────────────────────────────────────
VIDEO_PATH  = "videos/input6.mp4"
OUTPUT_PATH = "runs/final_output.mp4"
CSV_LOG     = "runs/track_log.csv"

# Use general model now; swap after training completes
MODEL_PATH  = "runs/detect/runs/train/barrel_model/weights/best.pt"
# MODEL_PATH = "runs/train/barrel_model/weights/best.pt"

CONFIDENCE  = 0.30
DEVICE      = "cuda"
SHOW_LIVE   = True
# ─────────────────────────────────────────────────────────

COLORS = [
    (255,56,56),   (255,157,151), (255,112,31),  (255,178,29),
    (207,210,49),  (72,249,10),   (146,204,23),  (61,219,134),
    (26,147,52),   (0,212,187),   (44,153,168),  (0,194,255),
    (52,69,147),   (100,115,255), (0,24,236),    (132,56,255),
    (82,0,133),    (203,56,255),  (255,149,200), (255,55,199),
]

def color_for(tid):
    return COLORS[int(tid) % len(COLORS)]

def draw_trail(frame, pts, color):
    for i in range(1, len(pts)):
        alpha     = i / len(pts)
        thickness = max(1, int(4 * alpha))
        cv2.line(frame, pts[i-1], pts[i], color, thickness, cv2.LINE_AA)

def put_label(frame, text, x1, y1, color):
    font = cv2.FONT_HERSHEY_SIMPLEX
    (tw, th), _ = cv2.getTextSize(text, font, 0.6, 2)
    cv2.rectangle(frame, (x1, y1-th-10), (x1+tw+8, y1), color, -1)
    cv2.putText(frame, text, (x1+4, y1-4), font, 0.6,
                (255,255,255), 2, cv2.LINE_AA)


def main():
    os.makedirs("runs", exist_ok=True)

    print(f"[INFO] Loading model: {MODEL_PATH}")
    model = YOLO(MODEL_PATH)

    tracker = DeepSort(
        max_age=50,
        n_init=2,
        nms_max_overlap=0.7,
        max_cosine_distance=0.4,
        embedder="mobilenet",
        half=True,
        embedder_gpu=True,
    )

    cap = cv2.VideoCapture(VIDEO_PATH)
    if not cap.isOpened():
        print(f"[ERROR] Cannot open: {VIDEO_PATH}")
        return

    W     = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H     = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    FPS   = cap.get(cv2.CAP_PROP_FPS) or 30
    TOTAL = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"[INFO] {W}x{H} @ {FPS:.0f}fps | {TOTAL} total frames")

    writer = cv2.VideoWriter(
        OUTPUT_PATH,
        cv2.VideoWriter_fourcc(*"mp4v"),
        FPS, (W, H)
    )

    csvfile    = open(CSV_LOG, "w", newline="")
    csv_writer = csv.writer(csvfile)
    csv_writer.writerow(
        ["frame","track_id","x1","y1","x2","y2","confidence","cx","cy"])

    trails      = {}
    unique_ids  = set()
    prev_ids    = set()
    id_switches = 0
    frame_idx   = 0
    fps_smooth  = 0.0
    t_prev      = time.time()

    print("[INFO] Tracking started. Press Q to quit.\n")

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_idx += 1

        # Detect
        results = model(frame, conf=CONFIDENCE,
                        device=DEVICE, verbose=False)[0]

        raw = []
        if results.boxes is not None:
            for box in results.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                conf = float(box.conf[0])
                cls  = int(box.cls[0])
                raw.append(([x1, y1, x2-x1, y2-y1], conf, cls))

        # Track
        tracks = tracker.update_tracks(raw, frame=frame)

        current_ids = set()
        for track in tracks:
            if not track.is_confirmed():
                continue

            tid  = track.track_id
            ltrb = track.to_ltrb()
            x1   = max(0, int(ltrb[0]))
            y1   = max(0, int(ltrb[1]))
            x2   = min(W, int(ltrb[2]))
            y2   = min(H, int(ltrb[3]))
            cx   = (x1+x2)//2
            cy   = (y1+y2)//2
            conf = track.det_conf or 0.0

            current_ids.add(tid)
            unique_ids.add(tid)

            if tid not in trails:
                trails[tid] = []
            trails[tid].append((cx, cy))
            if len(trails[tid]) > 90:
                trails[tid].pop(0)

            color = color_for(tid)
            draw_trail(frame, trails[tid], color)
            cv2.rectangle(frame, (x1,y1), (x2,y2), color, 2, cv2.LINE_AA)
            put_label(frame, f"ID:{tid}  {conf:.2f}", x1, y1, color)

            csv_writer.writerow(
                [frame_idx, tid, x1, y1, x2, y2,
                 f"{conf:.3f}", cx, cy])

        # ID switch count
        gone    = prev_ids - current_ids
        arrived = current_ids - prev_ids
        id_switches += min(len(gone), len(arrived))
        prev_ids = current_ids.copy()

        # FPS
        t_now      = time.time()
        fps_smooth = 0.9*fps_smooth + 0.1*(1.0/max(t_now-t_prev, 1e-6))
        t_prev     = t_now

        # HUD
        overlay = frame.copy()
        cv2.rectangle(overlay, (0,0), (265,160), (0,0,0), -1)
        cv2.addWeighted(overlay, 0.45, frame, 0.55, 0, frame)
        for i, line in enumerate([
            f"Frame      : {frame_idx}/{TOTAL}",
            f"FPS        : {fps_smooth:.1f}",
            f"Active     : {len(current_ids)}",
            f"Total IDs  : {len(unique_ids)}",
            f"ID switches: {id_switches}",
        ]):
            cv2.putText(frame, line, (10, 28+i*28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.62,
                        (0,255,100), 2, cv2.LINE_AA)

        writer.write(frame)

        if SHOW_LIVE:
            preview = cv2.resize(frame, (min(W,1280), min(H,720)))
            cv2.imshow("Barrel Tracker  [Q=quit]", preview)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        if frame_idx % 30 == 0:
            print(f"  Frame {frame_idx:5d}/{TOTAL} | "
                  f"Active:{len(current_ids):3d} | "
                  f"TotalIDs:{len(unique_ids):4d} | "
                  f"Switches:{id_switches:3d} | "
                  f"FPS:{fps_smooth:.1f}")

    cap.release()
    writer.release()
    csvfile.close()
    cv2.destroyAllWindows()

    print("\n" + "="*55)
    print("  TRACKING COMPLETE")
    print(f"  Frames processed  : {frame_idx}")
    print(f"  Unique IDs        : {len(unique_ids)}")
    print(f"  ID switches       : {id_switches}")
    print(f"  Output video      : {OUTPUT_PATH}")
    print(f"  CSV log           : {CSV_LOG}")
    print("="*55)


if __name__ == "__main__":
    main()  