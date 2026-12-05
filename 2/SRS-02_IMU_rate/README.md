# SRS-02 — IMU acquisition and attitude update >= 25 Hz

**Status: Met.**

The board daemon reads the LSM6DSV accelerometer and gyroscope over I2C on every tick of its 50 Hz control loop. On each tick it updates the gravity (attitude) estimate that roll, pitch and tilt are computed from. Every tick is stored in the action logs (`t`, `gyro`, `gravity`, `tilt`).

| Measure | Value |
|---|---|
| Runs analysed | 86 action logs (HOME, walk, sit/stand, grasp) |
| Update rate per run | min **48.5 Hz**, mean 49.5 Hz |
| Interval between samples | median 20.0 ms; 99.61% of 22728 intervals <= 40 ms; longest single gap 106 ms (89 gaps > 40 ms, occasional late control ticks) |
| Ticks with a new (changed) gyro sample | 100.0% |

Files:
- `imu_rate.png`: histogram of the sample intervals and the rate of each run.
- `imu_rate_per_log.csv`: one row per run.
