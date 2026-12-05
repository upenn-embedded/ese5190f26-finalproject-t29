# HRS-03 — at least 10 consecutive steps on a level surface with all ten leg servos

**Status: Met, with caveats.** 10 real walks that ended normally (Stop pressed, no abort) have 10 or more alternating steps.

The walk policy is the replica walk-1104 model (legacy profile) at 0.15 m/s, driven from the web page, and all ten leg servos are commanded. Steps are counted from the knee joint feedback: the knee angle minus its 0.5 s moving average, counting upward zero crossings on both legs, so one gait cycle = one step per leg. The best run is **0022-walk**: 21 gait cycles (about 42 steps) at 4.94 steps/s, knee swing 21.2/24.8 deg peak-to-peak, max tilt 13.1 deg.

Caveats:
- There was no motion capture, so step length and distance were not measured. Only one run gives indirect evidence of forward travel (see below).
- The legacy replica gait takes short, shuffling steps.
- 3 walks were stopped by the tilt protection (see SRS-03) and 3 by servo dropouts. They are not counted.

Files:
- `steps_0022-walk.png`: knee and hip pitch of both legs, plus tilt and the speed command.
- `steps_per_walk.csv`: every walk.
- `forward_travel_tof_0045.png`: in walk 0045 the ToF distance to a static obstacle ahead dropped from about 0.43 m to 0.05 m. This shows the robot travelled forward, about 0.4 m in 7.6 s, not only stepping in place.
