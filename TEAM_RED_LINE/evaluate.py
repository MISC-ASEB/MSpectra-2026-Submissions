# evaluate.py — full metrics report from CSV log
import pandas as pd
import os


def main():
    LOG = "runs/track_log.csv"
    if not os.path.exists(LOG):
        print(f"[ERROR] {LOG} not found. Run tracker_v2.py first.")
        return

    df = pd.read_csv(LOG)

    total_frames = df["frame"].nunique()
    unique_ids   = df["track_id"].nunique()
    avg_active   = df.groupby("frame")["track_id"].count().mean()
    max_active   = df.groupby("frame")["track_id"].count().max()
    avg_conf     = df["confidence"].mean()

    # Fragmentation: track disappeared then reappeared (gap > 8 frames)
    fragmented = 0
    for tid, grp in df.groupby("track_id"):
        frames = sorted(grp["frame"].tolist())
        for i in range(1, len(frames)):
            if frames[i] - frames[i-1] > 8:
                fragmented += 1
                break

    lengths = df.groupby("track_id")["frame"].count()

    print("\n" + "="*55)
    print("       CYLINDER TRACKING — EVALUATION REPORT")
    print("="*55)
    print(f"  Total frames tracked   : {total_frames}")
    print(f"  Unique objects (IDs)   : {unique_ids}")
    print(f"  Avg objects per frame  : {avg_active:.2f}")
    print(f"  Max objects per frame  : {max_active}")
    print(f"  Avg detection conf     : {avg_conf:.3f}")
    print(f"  Fragmented tracks      : {fragmented}")
    print(f"  Tracking consistency   : {max(0,100-fragmented*5):.1f}%")
    print("-"*55)
    print(f"  Track length mean      : {lengths.mean():.1f} frames")
    print(f"  Track length median    : {lengths.median():.1f} frames")
    print(f"  Track length min/max   : {lengths.min()} / {lengths.max()}")
    print("="*55)

    print("\n  Per-track summary:")
    print(f"  {'ID':>5}  {'Frames':>8}  {'Conf':>7}  {'Status'}")
    print("  " + "-"*38)
    for tid, grp in df.groupby("track_id"):
        fseen  = grp["frame"].nunique()
        aconf  = grp["confidence"].mean()
        flist  = sorted(grp["frame"].tolist())
        gapped = any(flist[i]-flist[i-1] > 8 for i in range(1, len(flist)))
        status = "fragmented" if gapped else "stable"
        print(f"  {int(tid):>5}  {fseen:>8}  {aconf:>7.3f}  {status}")
    print()


if __name__ == "__main__":
    main()