# HRS-01 — mounting positions for ten leg servos, five joints per leg

**Status: Met** (the design is built and running).

The robot has 10 HD-1910 leg servos, five per leg. The table comes from the joint map in the robot's action logs, which matches the board calibration in `~/models/config.json`.

| Leg | Joint | Servo ID |
|---|---|---|
| left | left_hip_yaw | 20 |
| left | left_hip_roll | 21 |
| left | left_hip_pitch | 22 |
| left | left_knee | 23 |
| left | left_ankle | 24 |
| right | right_hip_yaw | 10 |
| right | right_hip_roll | 11 |
| right | right_hip_pitch | 12 |
| right | right_knee | 13 |
| right | right_ankle | 14 |

Head and neck servos (not leg servos): neck_pitch (30), head_pitch (31), head_yaw (32), head_roll (33), plus the mouth servo 34.

Files:
- `joint_table.csv`
- `../SRS-04_MuJoCo_keyboard/`: the MJCF model used in simulation has the same 2 × 5 leg joints.
