# swap_model.py
# Run this after training completes to update tracker_v2.py
# to use your custom-trained barrel model

import os
import glob


def main():
    # Find best.pt
    pattern = "runs/train/barrel_model/weights/best.pt"
    
    # Also check inside runs/detect/ (YOLO sometimes nests it)
    patterns = [
        "runs/train/barrel_model/weights/best.pt",
        "runs/detect/runs/train/barrel_model/weights/best.pt",
        "runs/detect/runs/train/barrel_model2/weights/best.pt",
        "runs/detect/runs/train/barrel_model3/weights/best.pt",
    ]

    found = None
    for p in patterns:
        if os.path.exists(p):
            found = p
            break

    # Also try glob search
    if not found:
        results = glob.glob("runs/**/best.pt", recursive=True)
        if results:
            found = results[0]

    if not found:
        print("[ERROR] best.pt not found. Training may not be complete.")
        print("Check your runs/ folder manually.")
        return

    print(f"[OK] Found trained model: {found}")

    # Read tracker_v2.py
    with open("tracker_v2.py", "r") as f:
        content = f.read()

    # Swap model path
    old = 'MODEL_PATH  = "yolov8s.pt"'
    new = f'MODEL_PATH  = "{found}"'

    if old in content:
        content = content.replace(old, new)
        with open("tracker_v2.py", "w") as f:
            f.write(content)
        print(f"[OK] tracker_v2.py updated → MODEL_PATH = {found}")
        print("Now run: python tracker_v2.py")
    else:
        print("[INFO] MODEL_PATH line not found — update manually:")
        print(f'  MODEL_PATH  = "{found}"')


if __name__ == "__main__":
    main()