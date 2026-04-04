# ============================================================
#  Cylinder Tracker — Day 1
#  YOLOv8 + ByteTrack + Trajectory Overlay
# ============================================================

import cv2
import numpy as np
from ultralytics import YOLO
import supervision as sv

# ── CONFIG — edit these if needed ───────────────────────────
VIDEO_PATH  = "videos/conveyor.mp4"
OUTPUT_PATH = "runs/tracked_output.mp4"
CONFIDENCE  = 0.30     # detection threshold (lower = detect more)
IOU_THRESH  = 0.50     # NMS overlap threshold
DEVICE      = "cuda"   # GPU inference
SHOW_LIVE   = True     # set False if no display available
# ────────────────────────────────────────────────────────────


def main():
    # ── Load YOLO model ──────────────────────────────────────
    # yolov8n.pt = nano (fastest), auto-downloads ~6MB on first run
    # For Day 2 we'll replace this with your custom-trained model
    print("[INFO] Loading YOLO model...")
    model = YOLO("yolov8n.pt")
    print(f"[INFO] Running on: {DEVICE.upper()}")

    # ── ByteTracker setup ────────────────────────────────────
    tracker = sv.ByteTrack(
    track_activation_threshold=CONFIDENCE,
    lost_track_buffer=50,
    minimum_matching_threshold=0.8,
    frame_rate=30
)

    # ── Annotators ───────────────────────────────────────────
    box_annotator   = sv.BoxAnnotator(thickness=2)
    label_annotator = sv.LabelAnnotator(
        text_scale=0.55,
        text_thickness=2,
        text_padding=4
    )
    trace_annotator = sv.TraceAnnotator(
        thickness=2,
        trace_length=80     # how long the trail is (in frames)
    )

    # ── Open video ───────────────────────────────────────────
    cap = cv2.VideoCapture(VIDEO_PATH)
    if not cap.isOpened():
        print(f"[ERROR] Cannot open: {VIDEO_PATH}")
        return

    W   = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H   = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    FPS = cap.get(cv2.CAP_PROP_FPS) or 30
    TOTAL = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    print(f"[INFO] Video: {W}x{H}  FPS:{FPS:.1f}  Frames:{TOTAL}")

    writer = cv2.VideoWriter(
        OUTPUT_PATH,
        cv2.VideoWriter_fourcc(*"mp4v"),
        FPS, (W, H)
    )

    # ── Tracking state ───────────────────────────────────────
    frame_idx   = 0
    unique_ids  = set()
    fps_display = 0.0
    import time
    t_prev = time.time()

    print("[INFO] Tracking started. Press Q in preview window to stop early.")
    print("-" * 50)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_idx += 1

        # ── Detect ───────────────────────────────────────────
        results = model(
            frame,
            conf=CONFIDENCE,
            iou=IOU_THRESH,
            device=DEVICE,
            verbose=False
        )[0]

        detections = sv.Detections.from_ultralytics(results)

        # ── Track ────────────────────────────────────────────
        detections = tracker.update_with_detections(detections)

        if detections.tracker_id is not None:
            unique_ids.update(detections.tracker_id.tolist())

        # ── Build labels ─────────────────────────────────────
        labels = []
        if detections.tracker_id is not None:
            for tid, conf in zip(
                detections.tracker_id,
                detections.confidence if detections.confidence is not None
                else [0.0] * len(detections)
            ):
                labels.append(f"ID:{int(tid)}  {conf:.2f}")

        # ── Draw annotations ──────────────────────────────────
        frame = trace_annotator.annotate(frame.copy(), detections)
        frame = box_annotator.annotate(frame, detections)
        frame = label_annotator.annotate(frame, detections, labels=labels)

        # ── FPS counter ───────────────────────────────────────
        t_now = time.time()
        fps_display = 0.9 * fps_display + 0.1 * (1.0 / max(t_now - t_prev, 1e-6))
        t_prev = t_now

        # ── HUD overlay ───────────────────────────────────────
        hud = [
            f"Frame : {frame_idx}/{TOTAL}",
            f"FPS   : {fps_display:.1f}",
            f"Active: {len(detections)}  tracks",
            f"Total unique IDs: {len(unique_ids)}",
        ]
        for i, line in enumerate(hud):
            cv2.putText(
                frame, line,
                (12, 32 + i * 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.72, (0, 255, 80), 2, cv2.LINE_AA
            )

        # ── Write output ──────────────────────────────────────
        writer.write(frame)

        # ── Live preview ──────────────────────────────────────
        if SHOW_LIVE:
            preview = cv2.resize(frame, (min(W, 1280), min(H, 720)))
            cv2.imshow("Cylinder Tracker  [Q = quit]", preview)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("[INFO] Stopped by user.")
                break

        # Print progress every 30 frames
        if frame_idx % 30 == 0:
            print(f"  Frame {frame_idx:5d}  |  Active:{len(detections):3d}  "
                  f"|  Total IDs:{len(unique_ids):4d}  |  FPS:{fps_display:.1f}")

    # ── Cleanup ───────────────────────────────────────────────
    cap.release()
    writer.release()
    cv2.destroyAllWindows()

    print("\n" + "=" * 50)
    print("  TRACKING COMPLETE")
    print(f"  Frames processed : {frame_idx}")
    print(f"  Unique IDs seen  : {len(unique_ids)}")
    print(f"  Output saved to  : {OUTPUT_PATH}")
    print("=" * 50)


if __name__ == "__main__":
    main()