# SRS-05 — BH1750 ambient light acquisition over I2C

**Status: Met.**

The daemon reads the BH1750 on I2C bus 5 (`/dev/i2c-5`, address 0x23, continuous high-resolution mode) every 5th control tick, which is 10 Hz. Each value is stored in the action logs (`lux`) and streamed to the web page (panel 05).

- 67 real runs have BH1750 data. The readings range from 1.7 to 449.2 lx.
- Logs from before 2026-12-04 (0019) did not record the sensors yet.

Files:
- `bh1750_readings.png`
- `bh1750_per_log.csv`
