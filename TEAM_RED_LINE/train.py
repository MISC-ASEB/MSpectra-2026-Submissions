# train.py
import torch
import os
import yaml
from ultralytics import YOLO


def main():
    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")

    YAML = "dataset/Barrel-Detection-6/data.yaml"

    # Verify paths
    with open(YAML) as f:
        cfg = yaml.safe_load(f)

    print("\nDataset config:")
    for k, v in cfg.items():
        print(f"  {k}: {v}")

    for split in ["train", "val", "test"]:
        p = cfg.get(split, "")
        exists = os.path.exists(p)
        count  = len(os.listdir(p)) if exists else 0
        print(f"  [{split}] exists:{exists}  images:{count}")

    print("\nStarting training...\n")

    model = YOLO("yolov8s.pt")

    results = model.train(
        data=YAML,
        epochs=60,
        imgsz=640,
        batch=8,           # reduced from 16 → safer for 6GB VRAM
        device="cuda",
        name="barrel_model",
        project="runs/train",
        patience=15,
        save=True,
        save_period=10,
        plots=True,
        workers=0,         # CRITICAL on Windows — prevents multiprocessing error
        augment=True,
        mosaic=1.0,
        degrees=10.0,
        flipud=0.3,
        fliplr=0.5,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        verbose=True,
        exist_ok=True
    )

    best = os.path.join(str(results.save_dir), "weights", "best.pt")
    print("\n" + "="*55)
    print("  TRAINING COMPLETE")
    print(f"  Best weights → {best}")
    print("="*55)


if __name__ == "__main__":   # ← THIS is the fix for Windows multiprocessing
    main()