import cv2
import torch
import numpy as np
from ultralytics import YOLO
from collections import defaultdict

CONF             = 0.20
IOU              = 0.65
COSINE_THRESH    = 0.65
MAX_GALLERY_SIZE = 5

yolo_model = YOLO("yolov8n.pt")

gallery        = {}
gallery_buffer = defaultdict(list)
next_id        = [1]

def extract_embedding(frame, box):
    x1, y1, x2, y2 = map(int, box)
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(frame.shape[1], x2), min(frame.shape[0], y2)
    crop = frame[y1:y2, x1:x2]
    if crop.size == 0:
        return None
    crop_resized = cv2.resize(crop, (64, 64))
    hsv = cv2.cvtColor(crop_resized, cv2.COLOR_BGR2HSV)
    hist_h = cv2.calcHist([hsv], [0], None, [32], [0, 180]).flatten()
    hist_s = cv2.calcHist([hsv], [1], None, [32], [0, 256]).flatten()
    hist_v = cv2.calcHist([hsv], [2], None, [32], [0, 256]).flatten()
    embedding = np.concatenate([hist_h, hist_s, hist_v])
    embedding = embedding / (np.linalg.norm(embedding) + 1e-8)
    return embedding

def cosine_similarity(a, b):
    a = a / (np.linalg.norm(a) + 1e-8)
    b = b / (np.linalg.norm(b) + 1e-8)
    return float(np.dot(a, b))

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

def process_frame(frame):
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
        return []
    detections = []
    for box in boxes.xyxy.cpu().tolist():
        embedding = extract_embedding(frame, box)
        if embedding is None:
            continue
        c_id = match_or_create(embedding)
        x1, y1, x2, y2 = map(int, box)
        detections.append({
            "id": c_id,
            "x1": x1, "y1": y1,
            "x2": x2, "y2": y2
        })
    return detections