# Persistent Tracking of Cylindrical Objects on Conveyor Systems

## Team: mskcode

### Team Members
- **Smriti Kaul** (BL.SC.U4CSE24149)  
- **Mahadhii G** (BL.SC.U4CSE24158)  
- **Krishnapriya Gopalan** (BL.SC.U4CSE24224)  

---

## Problem Statement
Persistent Tracking of Cylindrical Objects on Conveyor Systems

## Company
**TB Solutions**

---

## Tech Stack

### Programming Language
- Python 3.x  

---

### Deep Learning and Object Detection
- **Framework:** PyTorch  
- **Model:** YOLOv8 (Ultralytics)  

**Purpose:**  
- Detect cylindrical objects in each frame  

---

### Multi-Object Tracking
- **Algorithm:** DeepSORT  

**Purpose:**  
- Assign unique IDs to detected objects  
- Maintain identity across frames  
- Minimize ID switching  

---

### Computer Vision Processing
- **Library:** OpenCV  

**Purpose:**  
- Video input and output  
- Frame extraction  
- Visualization (bounding boxes and IDs)  

---

### Feature Extraction (Re-Identification)
- **Method:** CNN-based embeddings (DeepSORT integrated)  

**Purpose:**  
- Capture object appearance features  
- Improve identity consistency across frames  

---

### Training Environment
- **Platform:** Google Colab  

**Purpose:**  
- Train YOLO model using GPU acceleration  
- Perform experiments efficiently  

---

### Deployment Environment
- **Platform:** Railway  

**Purpose:**  
- Host backend processing pipeline  
- Execute inference on uploaded videos  
- Return processed output  

---

### Backend Framework
- **Framework:** Flask / FastAPI  

**Purpose:**  
- Handle video upload requests  
- Execute detection and tracking pipeline  
- Serve processed results  

---

### Dataset and Annotation
- **Sources:** Roboflow, Custom Dataset  
- **Tools:** LabelImg, CVAT  

**Purpose:**  
- Annotate and prepare training data for object detection  

---

### Model Optimization
- YOLO Variant: **yolov8n (nano)**  
- Frame resizing  
- Reduced frame rate processing  

**Purpose:**  
- Enable efficient CPU-based inference during deployment  

---

## Pipeline Overview

Video Input  
→ Frame Extraction (OpenCV)  
→ Object Detection (YOLOv8)  
→ Feature Extraction (CNN embeddings)  
→ Tracking (DeepSORT)  
→ Visualization (OpenCV)  
→ Backend Processing (Flask on Railway)  
→ Output Video with Tracked IDs  

---

## Final Summary

A Python-based computer vision system using YOLOv8 for object detection and DeepSORT for multi-object tracking, with OpenCV handling video processing. The model is trained on Google Colab and deployed on Railway through a Flask-based backend.