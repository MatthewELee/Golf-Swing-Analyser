# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

Early-stage, script-based prototype for analyzing golf swing video using pose estimation. There is no
package manager manifest (no requirements.txt/pyproject.toml), no test suite, and no git history yet — treat
this as exploratory code rather than a packaged application. Dependencies are installed directly into the
system/user Python environment (mediapipe, opencv-python, numpy, pandas, scipy, tqdm, matplotlib).

## Pipeline architecture

The scripts form a linear, file-based pipeline. Each stage reads the previous stage's output file from disk
and writes its own output file — there is no shared driver script or CLI orchestration:

1. **`extract_landmarks.py`** — Runs MediaPipe Pose over a video file frame-by-frame and dumps raw landmarks
   (33 joints × x/y/z/visibility, normalized image coordinates) to a `<video>.landmarks.json` file. Run as
   `python3 extract_landmarks.py <video_path>` (defaults to `swing.mp4` if no arg given).

2. **`process_landmarks.py`** — Loads a `*.landmarks.json` file into a `(frames, 33, 3)` numpy array,
   interpolates missing/NaN detections per joint/axis, and applies a Savitzky-Golay filter to smooth the
   trajectories. Saves the result to a `.npz` file (`arr`, `fps`). The input/output filenames are currently
   hardcoded at the bottom of the script (`PXL_20260426_133517587.mp4.landmarks.json` →
   `PXL_20260426_133517587_landmarks_smooth.npz`) — update these paths when processing a different video.

3. **`analyze_swing.py`** — A library of geometry helpers (not a runnable script) operating on the
   `(frames, joints, 3)` array format. `angle_between(a, b, c)` computes the joint angle at `b` given three
   3D points, propagating NaN when landmarks are missing. `compute_elbow_angles(arr)` is a worked example
   using MediaPipe's landmark indices (`LEFT_SHOULDER=11, LEFT_ELBOW=13, LEFT_WRIST=15`). Extend this file
   with more joint-angle/metric functions as needed, following the same NaN-safe pattern.

4. **`visualize_3d.py`** — Loads a smoothed `.npz`, remaps normalized image coords to a simple (non-metric)
   3D visualization space via `to_vis_coords`, animates the skeleton using a hardcoded MediaPipe-topology
   edge list, and renders it with matplotlib's `FuncAnimation` to `swing_anim.mp4`. Input filename is
   hardcoded at the top of the script.

### Key data conventions

- **Landmark array shape**: `(n_frames, 33, 3)` throughout the pipeline, where the 33 joints follow
  MediaPipe Pose's landmark index order and the 3 channels are `(x, y, z)` in MediaPipe's normalized image
  coordinates (not metric/real-world units).
- **Missing data**: frames with no detected pose are represented as `NaN` in the array and are expected to
  be interpolated away in `process_landmarks.py` before downstream analysis.
- **File naming**: intermediate artifacts are named after the source video
  (`<video>.landmarks.json`, `<video_stem>_landmarks_smooth.npz`). Scripts currently hardcode these paths per
  video rather than accepting them as CLI args — when adding a new video, update the hardcoded paths in
  `process_landmarks.py` and `visualize_3d.py` (or generalize them to accept argv).

## Running the pipeline end-to-end

```bash
python3 extract_landmarks.py videos/<video.mp4> # -> <video.mp4>.landmarks.json
python3 process_landmarks.py                    # edit hardcoded paths first -> *_landmarks_smooth.npz
python3 visualize_3d.py                         # edit hardcoded path first -> swing_anim.mp4
```

Source videos to be processed live in `videos/`. `*.mp4` files (both source videos and rendered outputs like
`swing_anim.mp4`) are gitignored — they are not tracked in version control.

There is no build, lint, or test tooling configured in this repository.
