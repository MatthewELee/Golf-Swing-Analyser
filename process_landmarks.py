# Save as process_landmarks.py
import json, numpy as np, pandas as pd
from scipy.signal import savgol_filter

def load_landmarks(json_path):
    with open(json_path) as f:
        data = json.load(f)
    fps = data["fps"]
    frames = data["frames"]
    # 33 landmarks, frame_count x 33 x 3 (x,y,z) with NaNs for missing
    n_frames = len(frames)
    n_joints = 33
    arr = np.full((n_frames, n_joints, 3), np.nan, dtype=float)
    for i,fr in enumerate(frames):
        if fr["landmarks"]:
            for j,l in enumerate(fr["landmarks"]):
                arr[i,j,0] = l["x"]
                arr[i,j,1] = l["y"]
                arr[i,j,2] = l["z"]
    return arr, fps

def smooth_landmarks(arr, window=7, poly=2):
    # apply per-joint, per-axis
    arr_sm = arr.copy()
    n_frames, n_joints, _ = arr.shape
    for j in range(n_joints):
        for ax in range(3):
            series = arr[:,j,ax]
            mask = ~np.isnan(series)
            if mask.sum() < window:
                continue
            # interp missing
            xp = np.flatnonzero(mask)
            fp = series[mask]
            x = np.arange(n_frames)
            series_interp = np.interp(x, xp, fp)
            y = savgol_filter(series_interp, window_length=window if window%2==1 else window+1, polyorder=poly)
            arr_sm[:,j,ax] = y
    return arr_sm

if __name__ == "__main__":
    arr, fps = load_landmarks("PXL_20260426_133517587.mp4.landmarks.json")
    arr_smooth = smooth_landmarks(arr)
    # save to npz
    np.savez("PXL_20260426_133517587_landmarks_smooth.npz", arr=arr_smooth, fps=fps)
    print("Saved smoothed npz")