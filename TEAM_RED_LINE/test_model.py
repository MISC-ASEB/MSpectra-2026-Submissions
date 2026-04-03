# test_model.py — test trained model on a few images before full tracking
import glob
import os
from ultralytics import YOLO


def main():
    # Find best model
    candidates = glob.glob("runs/**/best.pt", recursive=True)
    if not candidates:
        print("[ERROR] No trained model found. Run train.py first.")
        return

    MODEL = candidates[0]
    print(f"[INFO] Testing model: {MODEL}")

    model = YOLO(MODEL)

    # Run on test images
    test_dir = "dataset/Barrel-Detection-6/test/images"
    images   = glob.glob(f"{test_dir}/*.jpg")[:10]  # first 10 images

    if not images:
        images = glob.glob(f"{test_dir}/*.png")[:10]

    if not images:
        print(f"[ERROR] No test images found in {test_dir}")
        return

    print(f"[INFO] Running on {len(images)} test images...\n")

    results = model(
        images,
        conf=0.3,
        device="cuda",
        save=True,
        project="runs/test_predictions",
        name="barrel_test",
        exist_ok=True
    )

    total_detections = sum(len(r.boxes) for r in results)
    print(f"\n  Images tested     : {len(images)}")
    print(f"  Total detections  : {total_detections}")
    print(f"  Avg per image     : {total_detections/len(images):.1f}")
    print(f"\n  Saved predictions → runs/test_predictions/barrel_test/")
    print("  Open that folder to visually check detection quality.")


if __name__ == "__main__":
    main()  