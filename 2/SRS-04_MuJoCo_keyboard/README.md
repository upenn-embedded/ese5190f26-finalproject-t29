# SRS-04 — keyboard-controlled forward, backward and turning in MuJoCo

**Status: Met.**

`combined_model/run.sh` opens the MuJoCo viewer with the trained velocity policy. The keys are W/X (forward/backward speed, ±0.025 m/s per press), A/D (turn left/right, ±0.1 rad/s per press) and Space (stop). The same key codes can be fed into the controller without a window. The test script `srs04_keyboard_test.py` does this in the sequence W×6 → Space → X×6 → Space → A×5 → Space → D×5 → Space and records the robot base.

| Segment | Keyboard command | Measured in simulation |
|---|---|---|
| forward (W) | 0.15 m/s, 0.0 rad/s | 0.084 m/s, 0.032 rad/s |
| backward (X) | -0.15 m/s, 0.0 rad/s | -0.06 m/s, 0.043 rad/s |
| turn left (A) | 0.0 m/s, 0.5 rad/s | 0.002 m/s, 0.307 rad/s |
| turn right (D) | 0.0 m/s, -0.5 rad/s | -0.001 m/s, -0.198 rad/s |

The robot did not fall (lowest base height 0.115 m) and ended in state `standing`.

Files:
- `srs04_keyboard_drive.png`: trajectory, and commanded vs measured speeds.
- `key_presses.csv`: every key press, whether it was accepted, and the resulting command.
- `srs04_run.json`: the full trace.
- `srs04_keyboard_test.py`

To run it interactively: `bash /home/zhichao/supermimic/combined_model/run.sh`, then press W/X/A/D/Space in the window.
