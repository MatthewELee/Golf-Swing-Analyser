# Save as visualize_3d.py
import numpy as np, matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D

# set this to your smoothed arr loaded from npz
data = np.load("PXL_20260426_133517587_landmarks_smooth.npz")  # arr, fps
arr = data["arr"]
fps = float(data["fps"])
n_frames = arr.shape[0]

# convert normalized image coords to a simple camera-space: x -> left-right, y reversed, z as depth multiplier
# This is just for visualization; not metric.
def to_vis_coords(point):
    if np.any(np.isnan(point)): return np.array([np.nan,np.nan,np.nan])
    x = (point[0]-0.5)     # center
    y = -(point[1]-0.5)    # flip y for plotting
    z = -point[2]          # make increasing z toward viewer
    return np.array([x,y,z])

vis = np.array([[to_vis_coords(arr[f,t]) for t in range(arr.shape[1])] for f in range(n_frames)])

# define skeleton edges (MediaPipe topology subset)
edges = [
    (11,13),(13,15),  # left arm
    (12,14),(14,16),  # right arm
    (11,12),(23,24),  # shoulders / hips
    (11,23),(12,24),  # shoulder -> hip
    (23,25),(25,27),  # left leg
    (24,26),(26,28)   # right leg
]

fig = plt.figure(figsize=(6,8))
ax = fig.add_subplot(111, projection='3d')
ax.set_xlim(-0.6,0.6); ax.set_ylim(-0.6,0.6); ax.set_zlim(-0.6,0.6)
lines = [ax.plot([],[],[], lw=3)[0] for _ in edges]
scatter = ax.scatter([],[],[], s=20)

def init():
    for ln in lines: ln.set_data([],[]); ln.set_3d_properties([])
    scatter._offsets3d = ([],[],[])
    return lines + [scatter]

def update(frame):
    pts = vis[frame]  # 33x3
    xs = pts[:,0]; ys = pts[:,1]; zs = pts[:,2]
    for i,(a,b) in enumerate(edges):
        xa,ya,za = pts[a]
        xb,yb,zb = pts[b]
        lines[i].set_data([xa,xb],[ya,yb])
        lines[i].set_3d_properties([za,zb])
    scatter._offsets3d = (xs,ys,zs)
    ax.set_title(f"Frame {frame}/{n_frames}")
    return lines + [scatter]

anim = FuncAnimation(fig, update, frames=range(0,n_frames,2), init_func=init, blit=False, interval=1000/fps*2)
anim.save("swing_anim.mp4", dpi=150)
print("Saved swing_anim.mp4")