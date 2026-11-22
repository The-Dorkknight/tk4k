Machine: Linux-6.18.44-fc-v726-x86_64-with-glibc2.39, Python 3.13.18, 2 CPUs, video driver (default)

| Case | Renderer used | First frame (s) | CPU over 4 s | Frames in 4 s | Peak RSS (MB) |
|---|---|---|---|---|---|
| idle / default | opengles2 / x11 | 0.105 | 0.20% | 2 | 117 |
| idle / software | software / x11 | 0.100 | 0.34% | 2 | 119 |
| busy / default | opengles2 / x11 | 0.094 | 7.80% | 80 | 117 |
| busy / software | software / x11 | 0.097 | 16.91% | 80 | 119 |

## Pinned to one core (taskset -c 0), same sandbox

| Case | Renderer used | First frame (s) | CPU over 4 s | Frames in 4 s | Peak RSS (MB) |
|---|---|---|---|---|---|
| idle / default | opengles2 / x11 | 0.121 | 0.15% | 2 | 121 |
| idle / software | software / x11 | 0.107 | 0.47% | 2 | 119 |
| busy / default | opengles2 / x11 | 0.107 | 12.83% | 148 | 117 |
| busy / software | software / x11 | 0.107 | 22.86% | 140 | 119 |

(The one-core table was measured before the animation fix: its busy rows show about 148 frames instead of 80.)

## SDL dummy driver (no window), same sandbox, before the animation fix

| Case | Renderer used | First frame (s) | CPU over 4 s | Frames in 4 s | Peak RSS (MB) |
|---|---|---|---|---|---|
| idle / default | software / dummy | 0.039 | 2.34% | 2 | 23 |
| idle / software | software / dummy | 0.040 | 2.31% | 2 | 23 |
| busy / default | software / dummy | 0.036 | 21.51% | 144 | 23 |
| busy / software | software / dummy | 0.037 | 21.10% | 143 | 23 |

Dummy-driver idle CPU (about 2 %) is the driver polling; real X11 blocks.

## Always-redrawing comparison (what a typical 60 fps immediate-mode loop does), same sandbox

Measured with a test widget that asks for a new frame every 16 ms (steady state, 4 s):

- opengles2 / x11 (Mesa software GL): cpu 20.1 %, 239 frames (60/s)
- software / x11: cpu 40.5 %, 241 frames (60/s)
