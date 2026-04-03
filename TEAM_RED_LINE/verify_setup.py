# Run this to diagnose any setup problem
import sys
print(f"Python: {sys.version}")

try:
    import torch
    print(f"PyTorch: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")
        print(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
except Exception as e:
    print(f"PyTorch ERROR: {e}")

try:
    from ultralytics import YOLO
    print("Ultralytics: OK")
except Exception as e:
    print(f"Ultralytics ERROR: {e}")

try:
    import supervision as sv
    print(f"Supervision: {sv.__version__}")
except Exception as e:
    print(f"Supervision ERROR: {e}")

try:
    import cv2
    print(f"OpenCV: {cv2.__version__}")
except Exception as e:
    print(f"OpenCV ERROR: {e}")

print("\nAll checks done.")