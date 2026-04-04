import cv2
import torch
import numpy as np
from ultralytics import YOLO
from collections import defaultdict
import torchreid

# ─── CONFIG ───────────────────────────────────────────────
CONF             = 0.20
IOU              = 0.65
COSINE_THRESH    = 0.65
MAX_GALLERY_SIZE = 5

# ─── LOAD MODELS ONCE AT STARTUP ──────────────────────────
yolo_model = YOLO("yolov8n.pt")

extractor = torchreid.utils.FeatureExtractor(
    model_name = "osnet_x0_25",
    model_path = "",
    device     = "cuda" if torch.cuda.is_available() else "cpu"
)

# ─── REID STATE ───────────────────────────────────────────
gallery        = {}
gallery_buffer = defaultdict(list)
next_id        = [1]

# ─── RESET BETWEEN REQUESTS ───────────────────────────────
def reset_state():
    gallery.clear()
    gallery_buffer.clear()
    next_id[0] = 1

# ─── EMBEDDING EXTRACTION ─────────────────────────────────
def extract_embedding(frame, box):
    x1, y1, x2, y2 = map(int, box)
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(frame.shape[1], x2), min(frame.shape[0], y2)
    crop = frame[y1:y2, x1:x2]
    if crop.size == 0:
        return None
    crop_resized = cv2.resize(crop, (128, 256))
    crop_rgb     = cv2.cvtColor(crop_resized, cv2.COLOR_BGR2RGB)
    with torch.no_grad():
        embedding = extractor([crop_rgb])
    return embedding[0].cpu().numpy()

# ─── COSINE SIMILARITY ────────────────────────────────────
def cosine_similarity(a, b):
    a = a / (np.linalg.norm(a) + 1e-8)
    b = b / (np.linalg.norm(b) + 1e-8)
    return float(np.dot(a, b))

# ─── MATCH OR CREATE NEW ID ───────────────────────────────
def match_or_create(embedding):
    best_id, best_sim = None, -1.0

    for cid, stored_emb in gallery.items():
        sim = cosine_similarity(embedding, stored_emb)
        if sim > best_sim:
            best_id, best_sim = cid, sim

    if best_sim >= COSINE_THRESH:
        gallery_buffer[best_id].append(embedding)
        if len(gallery_buffer[best_id]) > MAX_GALLERY_SIZE:
            gallery_buffer[best_id].pop(0)
        gallery[best_id] = np.mean(gallery_buffer[best_id], axis=0)
        return best_id
    else:
        new_cid = next_id[0]
        next_id[0] += 1
        gallery[new_cid]        = embedding
        gallery_buffer[new_cid] = [embedding]
        return new_cid

# ─── MAIN PIPELINE FUNCTION ───────────────────────────────
def run_pipeline(input_path: str, output_path: str):
    reset_state()

    cap = cv2.VideoCapture(input_path)
    w   = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h   = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)

    out = cv2.VideoWriter(
        output_path,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps, (w, h)
    )

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        results = yolo_model.track(
            frame,
            tracker      = "bytetrack.yaml",
            classes      = [39, 41],
            conf         = CONF,
            iou          = IOU,
            agnostic_nms = True,
            persist      = True,
            verbose      = False
        )

        boxes = results[0].boxes
        if boxes is None or boxes.id is None:
            out.write(frame)
            continue

        for box in boxes.xyxy.cpu().tolist():
            embedding = extract_embedding(frame, box)
            if embedding is None:
                continue

            c_id = match_or_create(embedding)

            x1, y1, x2, y2 = map(int, box)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 220, 0), 2)
            cv2.putText(
                frame, f"can  ID:{c_id}",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 220, 0), 2
            )

        out.write(frame)

    cap.release()
    out.release()