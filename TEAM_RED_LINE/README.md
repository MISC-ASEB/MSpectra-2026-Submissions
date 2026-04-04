TEAM : RED LINE

TEAM MEMBERS :
S LALITHYA VARMA [BL.AI.U4AID24062]
K VENKATA KRISHNA [BL.AI.U4AID24035]
A ASWAN SHAREEN [BLL.AI.U4AID24072]

PROBLEM STATEMENT [FROM TB SOLUTIONS]:
 Persistent Tracking of Cylindrical Objects on Conveyor Systems
In modern manufacturing and logistics environments, conveyor belt systems are
widely used to transport cylindrical objects continuously across different
processing stages. A key challenge in such systems is maintaining the identity of
each individual cylinder throughout its movement. While computer vision models
such as YOLO are commonly used for object detection, they often struggle with
persistent tracking across frames. This leads to the same physical cylinder being
assigned multiple identities or being re-detected as a new object over time,
especially in long video sequences or under conditions like occlusion, motion blur,
or overlapping objects.
This problem focuses on developing a robust tracking system that ensures each
cylinder is uniquely identified and consistently tracked across frames while in
motion on a conveyor belt. The solution should overcome limitations of frame-by
frame detection and implement reliable multi-object tracking, minimizing identity
switches and duplicate detections. The system should be capable of operating in
real-time and be resilient to variations in speed, lighting, and object proximity.

Primary objectives:
1. Detect every cylindrical object in every video frame with high accuracy
2. Assign a unique, persistent ID to each object from entry to exit
3. Maintain that same ID through occlusion, speed changes, and lighting variation
4. Minimize identity switches — the #1 failure mode in object tracking
5. Operate in real-time at 25+ frames per second

Success metrics:
- Unique ID consistency across all frames: target 95%+
- ID switches per video: target under 5
- Detection confidence: target above 0.70 average
- Processing speed: target 30+ FPS on GPU hardware

TECH STACK USED:
Detection Model: YOLOv8s (You Only Look Once — Version 8 Small)
- Detects cylindrical objects in under 20ms per frame
- Trained on 321 custom barrel/cylinder images
- Transfer learning from COCO pretrained weights

Tracking Algorithm: DeepSORT
- Kalman Filter: mathematically predicts object position between frames
- Hungarian Algorithm: optimally matches detections to existing tracks
- MobileNet Re-ID: appearance features allow re-identification after occlusion

Supporting Libraries:
- OpenCV: video I/O, frame annotation, trajectory drawing
- PyTorch + CUDA: GPU-accelerated neural network inference
- Roboflow: dataset management and annotation platform

Link to access Video Demo : https://aseblr-my.sharepoint.com/:v:/g/personal/bl_ai_u4aid24035_bl_students_amrita_edu/IQBhhZ88dSFATI1GjxdLbpx6ASf9-1BBVlCQiS-p9HMQM3Q?nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0&e=JdqEKa

Link to access Presentation : https://aseblr-my.sharepoint.com/:p:/g/personal/bl_ai_u4aid24035_bl_students_amrita_edu/IQBxEHmfqjYNSbGLwqmgXpWHAfE_r3HBM3uuyv0nzzBVzQ4?e=AgY1Wa
Hardware: NVIDIA GeForce RTX 3050 6GB (CUDA 13.0)
Language: Python 3.13
