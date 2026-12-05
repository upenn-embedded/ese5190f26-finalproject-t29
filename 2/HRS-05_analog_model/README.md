# HRS-05 — Equivalent Sharp analog input (ToF-based replay)

**Evidence classification:** The source is the real-robot ToF plot from trial `0045-walk` ([original figure](../HRS-03_steps/forward_travel_tof_0045.png)). Its distance values were approximately digitized from the plot at 0.1 s spacing, not exported from raw logs. The Sharp voltages and ADC codes are model estimates. This replay does not contain physical Sharp ADC acquisition records.

## Model

[Sharp GP2Y0A21YK0F datasheet](https://global.sharp/products/device/lineup/data/pdf/datasheet/gp2y0a21yk_e.pdf), Figure 2 (p. 5), gives representative nonlinear output characteristics over 0.10–0.80 m. The approximate anchor points used are:

| Distance (m) | Voltage (V) |
|---:|---:|
| 0.10 | 2.32 |
| 0.15 | 1.65 |
| 0.20 | 1.30 |
| 0.25 | 1.08 |
| 0.30 | 0.93 |
| 0.40 | 0.74 |
| 0.50 | 0.61 |
| 0.60 | 0.51 |
| 0.70 | 0.45 |
| 0.80 | 0.40 |

Interpolate linearly in reciprocal distance between adjacent anchors. For an ideal 10-bit converter with assumed 5 V reference, use `round(1023 * V / 5)`. Do not extrapolate outside 0.10–0.80 m. The 0.1 s spacing describes digitization, not the real Sharp or ADC sampling frequency. No noise, independent error measurements, sensor-to-sensor variation or ADC hardware nonidealities are modeled.

| Reference distance (m) | Nominal modeled output (V) | Expected ADC code |
|---:|---:|---:|
| 0.20 | 1.300 | 266 |
| 0.40 | 0.740 | 151 |
| 0.60 | 0.510 | 104 |

The replay contains 77 points: 44 valid model predictions and 33 below-range samples. The valid voltage and code ranges are 0.664–2.243 V and 136–459 respectively.

![Offline model replay](sharp_model_trace.png)

[Full equivalent input CSV](sharp_model_estimates.csv) · [Calibration reference CSV](sharp_calibration_reference.csv). Empty voltage/code cells indicate out-of-range points. `MODEL_ESTIMATE` is not a hardware measurement.

## Model validation result

**Complete:** 44/44 valid replay ADC codes and 3/3 nominal calibration codes match the ideal conversion formula. All 33 below-range samples are correctly excluded. These checks establish numerical consistency, not hardware accuracy.

## Subsequent hardware acceptance

**Passed (team-reported).** The team reports that subsequent Sharp analog-input hardware acceptance passed. The later test records, including raw ADC samples and measured errors at the three reference distances, are not included in the archive. The earlier offline replay remains a separate model-evaluation dataset.
