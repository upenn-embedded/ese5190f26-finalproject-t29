# SRS-01 — self-test and standing pose within 5 s after power-on

**Status: Partial.**

What is done:
- **Self-test.** When the controller starts, it checks the servo bus (15 servos, voltage), the IMU, the ToF sensor and the BH1750 before it reports `ready`. That happened 4 times in this log. Before every motion it also checks the servos, torque, tilt and pose.
- **Standing pose.** HOME takes the robot from its current pose to the standing pose and then checks the result (joint error, torque on all 15 servos). In 45 real runs, HOME took **4.27-4.32 s** from the command to a verified standing pose, with a joint error of 0.28-2.59 deg.

What is missing:
- The time is not measured from power-on. Linux on the Radxa board takes tens of seconds to boot, and the controller is started over USB/SSH from the PC, not automatically at boot.
- To meet the requirement as written, the controller would need to start automatically at boot (systemd) with HOME issued automatically. Even then, the boot time alone exceeds 5 s.

Files:
- `home_time.png`
- `home_runs.csv`
