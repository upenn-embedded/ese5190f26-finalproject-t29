# HRS-04 — stopped robot stays in double support for 30 s

**Status: Met.**

After HOME the robot stands on both feet. The servos hold the HOME pose (with the selected 2-6 deg lean) and no policy runs. `events.log` records the end of each HOME and the next action, and the next action records the body tilt at its start. A hold counts if it lasted 30 s or more and the tilt was still under 15 deg when the next action began.

| Hold | Ended by | Tilt at the end |
|---|---|---|
| 454.0 s | begin walk | 2.4 deg |
| 131.4 s | begin home | 6.99 deg |
| 36.1 s | begin walk | 6.73 deg |

Caveat: during a hold the tilt is only recorded at its end, not continuously. Holds that ended with a large tilt (the robot was picked up or laid down by hand between tests) are shown in grey and not counted.

Files:
- `stand_holds.png`
- `stand_holds.csv`
