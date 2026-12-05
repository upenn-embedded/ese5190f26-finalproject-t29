# SRS-03 — stop gait within 200 ms when tilt > 20 deg

**Status: Met.** It happened 3 times on the real robot.

The walk loop runs at 50 Hz. On every tick it compares the IMU tilt estimate with `walk.tilt_limit_deg = 20`. When the tilt is over the limit, the gait policy is aborted in that same tick. The servos then hold the current pose and no further gait targets are sent (daemon `Walk.step` → `Abort` → `abort()`).

In every case below, the last logged tick was under 20 deg and the next tick was over 20 deg. The gait stopped in that tick, so the time from crossing the limit to stopping the gait is at most one control period (20 ms), well inside the 200 ms limit. The aborting tick itself is not written to the rows; its tilt value comes from the abort reason.

| Log | Last logged tilt | Tilt at abort | Crossing → stop |
|---|---|---|---|
| 0054-walk | 19.3 deg | 23.1 deg | <= 20 ms |
| 0059-walk | 19.4 deg | 21.6 deg | <= 20 ms |
| 0086-walk | 19.6 deg | 22.5 deg | <= 20 ms |

Files:
- `tilt_stop_cases.png`: tilt over time with the 20 deg line and the stop point.
- `tilt_stop_cases.csv`
