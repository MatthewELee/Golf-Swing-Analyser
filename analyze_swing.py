import numpy as np

def angle_between(a, b, c):
    # a, b, c are (3,), compute angle at b
    BA = a - b
    BC = c - b
    # handle nan
    if np.any(np.isnan(BA)) or np.any(np.isnan(BC)):
        return np.nan
    dot = np.dot(BA, BC)
    norm = np.linalg.norm(BA)*np.linalg.norm(BC)
    if norm == 0:
        return np.nan
    cosang = np.clip(dot / norm, -1.0, 1.0)
    angle_rad = np.arccos(cosang)
    return np.degrees(angle_rad)

# Example mapping (MediaPipe indexes):
# LEFT_SHOULDER = 11, LEFT_ELBOW = 13, LEFT_WRIST = 15
LEFT_SHOULDER = 11; LEFT_ELBOW = 13; LEFT_WRIST = 15

def compute_elbow_angles(arr): # arr: frames x joints x 3
    n_frames = arr.shape[0]
    angles = np.full(n_frames, np.nan)
    for i in range(n_frames):
        a = arr[i, LEFT_SHOULDER]
        b = arr[i, LEFT_ELBOW]
        c = arr[i, LEFT_WRIST]
        angles[i] = angle_between(a,b,c)
    return angles