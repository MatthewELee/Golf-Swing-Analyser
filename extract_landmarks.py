# Save as extract_landmarks.py
import cv2, mediapipe as mp
import numpy as np
import pandas as pd
from tqdm import tqdm
import json
import os

mp_pose = mp.solutions.pose

def extract_from_video(video_path, output_json):
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    out = {"video": os.path.basename(video_path), "fps": fps, "frames": []}

    with mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5) as pose:
        frame_idx = 0
        pbar = tqdm(total=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)), desc="Extracting")
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            h, w = frame.shape[:2]
            img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            res = pose.process(img_rgb)

            frame_data = {"frame_idx": frame_idx, "landmarks": None}
            if res.pose_landmarks:
                lm = []
                for l in res.pose_landmarks.landmark:
                    # store normalized coords + z
                    lm.append({"x": l.x, "y": l.y, "z": l.z, "visibility": getattr(l, "visibility", None)})
                frame_data["landmarks"] = lm
            out["frames"].append(frame_data)
            frame_idx += 1
            pbar.update(1)
        pbar.close()
    with open(output_json, "w") as f:
        json.dump(out, f)
    cap.release()
    print("Saved:", output_json)

if __name__ == "__main__":
    import sys
    video_path = sys.argv[1] if len(sys.argv)>1 else "swing.mp4"
    extract_from_video(video_path, video_path + ".landmarks.json")