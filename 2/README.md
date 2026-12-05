# Microduck: requirement evidence (status 2026-12-05)

There is one folder per requirement that can be shown now. Each folder has its own `README.md`, figures and the data behind them.

All real-robot evidence comes from the controller logs written on the Radxa board (`~/control/logs`, copied to `/mnt/data/new/Control/logs/board_logs`), recorded on 2026-12-03 and 2026-12-04. The simulation evidence is a fresh headless MuJoCo run.

## Summary

| ID | Requirement (short) | Status | Evidence | Folder |
|---|---|---|---|---|
| SRS-01 | Self-test, standing within 5 s of power-on | **Partial** | Startup self-test (servos, IMU, ToF, BH1750) and a self-checked HOME to the standing pose in 4.27–4.32 s (45 runs). Not measured from power-on: board boot plus a manual controller start take much longer than 5 s. | `SRS-01_startup_home/` |
| SRS-02 | IMU data and attitude update >= 25 Hz | **Met** | 86 real runs: 48.5–50 Hz (median interval 20 ms) | `SRS-02_IMU_rate/` |
| SRS-03 | Tilt > 20 deg → stop gait within 200 ms | **Met** | 3 real walks: the gait stopped in the same 20 ms tick that the tilt crossed 20 deg | `SRS-03_tilt_stop/` |
| SRS-04 | MuJoCo keyboard forward / backward / turning | **Met** | Key codes W/X/A/D/Space drive the sim robot: +0.37 m forward, about 0.25 m back, ±0.2–0.3 rad/s turns, no fall | `SRS-04_MuJoCo_keyboard/` |
| SRS-05 | BH1750 light readings over I2C | **Met** | I2C bus 5 at 10 Hz; 67 real runs logged | `SRS-05_BH1750_I2C/` |
| SRS-06 | LED on 2 s when back in the initial state | Not done | No LED is fitted or driven yet. The "back in the initial state" event (HOME finished) already exists in the controller, so the LED only needs a GPIO output on that event. | — |
| HRS-01 | 10 leg servos, 5 joints per leg | **Met** | Joint table: hip yaw/roll/pitch, knee, ankle × 2 (IDs 10–14, 20–24) | `HRS-01_leg_servos/` |
| HRS-02 | Moving all servos does not reset the MCU or lose sensors | Not met | Dropouts were seen during motion: several servos lost from the bus, and three times the whole board lost power and rebooted. The supply voltage sagged to 7.4 V. Power and cabling need fixing (see below). | — |
| HRS-03 | >= 10 consecutive steps on a level surface | **Met, with caveats** | 10 walks with 10 or more alternating steps (best: 42 steps in 8.5 s). Step length was not measured; one run shows about 0.4 m of forward travel from ToF. | `HRS-03_steps/` |
| HRS-04 | Stopped robot stands 30 s in double support | **Met** | Holds after HOME of 454 s, 131 s and 36 s, still upright at the end | `HRS-04_standing_30s/` |
| HRS-05 | Sharp GP2Y0A21YK0F IR distance, ±0.05 m | **Passed (team-reported)** | ToF-based replay completed. The team reports passing subsequent Sharp hardware acceptance; raw ADC readings and measured reference-distance errors from that later test are not supplied. | [HRS-05_analog_model](HRS-05_analog_model/README.md) |
| HRS-06 | BH1750 lower when covered | **Met** | 69 cover events: the covered reading was always below the uncovered one (median ratio 0.27, max 0.49) | `HRS-06_BH1750_cover/` |
| HRS-07 | LED shows return to the initial state | Not done | Same as SRS-06: no LED hardware yet | — |

## Notes for the report

- **HRS-02 evidence of failure.** `events.log` and the action logs record the servo dropouts. In walk 0033 nine servos dropped; sit/stand 0062 lost 14 servos; most other dropouts involved IDs 10–14 and 34. They happen at the start of a motion, when the current rises, and the lowest servo voltage then reads 7.4–7.9 V. Three times the board itself lost power and rebooted. Likely causes are a loose shared bus cable and connector on the right leg / mouth branch, plus a weak battery.
- **Board clock.** The Radxa board has no real-time clock, so the wall-clock dates inside the logs (2026-08-13) are wrong. Log numbers (`NNNN-mode.json`) give the true order.
- **Lost logs.** Six logs (0035–0038, 0092, 0093) were destroyed by power cuts. The controller now writes logs with fsync and rename so this cannot happen again.
- **Per-run sensor plots.** `/mnt/data/1` has IMU, BH1750 and ToF plots for every successful sit/stand, walk and grasp run.

## How to regenerate

```bash
cd /mnt/data/new/Control
# real-robot evidence (needs the board logs) + the simulation result folder
/home/zhichao/supermimic/simple_movements/.venv/bin/python tools/requirements_evidence.py logs/board_logs /mnt/data/2 <srs04 sim dir>
# SRS-04 simulation (headless, CUDA)
cd /home/zhichao/supermimic/combined_model
MUJOCO_GL=egl bash ../simple_movements/scripts/launch.sh /mnt/data/new/Control/tools/srs04_keyboard_test.py <srs04 sim dir>
```
