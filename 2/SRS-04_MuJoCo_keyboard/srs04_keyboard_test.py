"""SRS-04 evidence: drive the combined_model MuJoCo controller with the SAME key codes the viewer uses
(W/X/A/D/Space -> forward/backward/left/right/stop), headless, and record the robot base trajectory."""
import importlib.util, json, math, sys
from pathlib import Path
import numpy as np
import torch

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
ROOT = Path('/home/zhichao/supermimic/combined_model')
spec = importlib.util.spec_from_file_location('combined_control', ROOT / 'control.py')
ctl = importlib.util.module_from_spec(spec); sys.modules['combined_control'] = ctl; spec.loader.exec_module(ctl)

KEYS = {87: 'forward', 88: 'backward', 65: 'left', 68: 'right', 32: 'stop'}   # GLFW codes, same table as control.py
# segments: (key code, presses, ticks to hold after the last press). Each segment starts only when the robot is
# standing and stable again (like a person waiting before pressing the next key); Space ends each segment.
SEGMENTS = [(87, 6, 300), (88, 6, 300), (65, 5, 300), (68, 5, 300)]
END = 4000
class A: device = 'cuda:0'; headless = True; seed = 20261111
bundle = torch.load(ROOT / 'combined_model.pt', map_location='cpu', weights_only=True, mmap=True)
torch.set_float32_matmul_precision('high')
rows, keylog = [], []
with torch.inference_mode():
    r = ctl.load('velocity', A, bundle)
    r.reset(); c = r.controller
    seg_i, presses, hold_until, phase = 0, 0, 0, 'wait'
    def send(tick, code):
        ok = c.command(KEYS[code])
        keylog.append(dict(tick=tick, time_s=round(tick * .02, 2), key={87: 'W', 88: 'X', 65: 'A', 68: 'D', 32: 'Space'}[code],
                           command=KEYS[code], accepted=bool(ok), state=c.state,
                           requested_vx=round(float(c.requested_velocity[0, 0]), 3), requested_wz=round(float(c.requested_velocity[0, 2]), 3)))
        return ok
    for tick in range(END):
        if seg_i < len(SEGMENTS):
            code, n, hold = SEGMENTS[seg_i]
            if phase == 'wait' and c.state == 'standing' and c.stable_ticks >= 8 and c.idle_ticks >= 50:
                phase = 'press'
            if phase == 'press' and tick % 3 == 0:
                if send(tick, code):
                    presses += 1
                if presses == n:
                    phase, hold_until = 'hold', tick + hold
            elif phase == 'hold' and tick >= hold_until:
                send(tick, 32); seg_i += 1; presses = 0; phase = 'wait'
        elif c.state == 'standing' and c.idle_ticks >= 100:
            break
        c.step()
        s = c.env.state()[0].cpu().numpy()
        w, x, y, z = s[3:7]
        yaw = math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
        rows.append(dict(t=tick * .02, x=float(s[0]), y=float(s[1]), z=float(s[2]), yaw=yaw, state=c.state,
                         cmd_vx=float(c.requested_velocity[0, 0]), cmd_wz=float(c.requested_velocity[0, 2])))
    r.close()

json.dump(dict(keys=keylog, rows=rows, events=c.events), open(OUT / 'srs04_run.json', 'w'))
t = np.array([q['t'] for q in rows]); X = np.array([q['x'] for q in rows]); Y = np.array([q['y'] for q in rows])
Z = np.array([q['z'] for q in rows]); yaw = np.unwrap([q['yaw'] for q in rows])
vxc = np.array([q['cmd_vx'] for q in rows]); wzc = np.array([q['cmd_wz'] for q in rows])
dt = .02
vx_body = np.gradient(X, dt) * np.cos(yaw) + np.gradient(Y, dt) * np.sin(yaw)
k = 25; sm = lambda v: np.convolve(v, np.ones(k) / k, mode='same')
names = {'W': 'forward (W)', 'X': 'backward (X)', 'A': 'turn left (A)', 'D': 'turn right (D)'}
segs = {}
for kl in keylog:
    if kl['key'] in names and kl['accepted']:
        segs.setdefault(names[kl['key']], [kl['time_s'], None])[0]
    if kl['key'] == 'Space':
        for v in segs.values():
            if v[1] is None: v[1] = kl['time_s']
segs = {k: (a + 2.0, b) for k, (a, b) in segs.items()}   # skip the first 2 s (ramp-up) of each segment
summary = {}
for name, (a, b) in segs.items():
    m = (t >= a) & (t < b)
    summary[name] = dict(window_s=[a, b], cmd_vx=round(float(vxc[m].mean()), 3), cmd_wz=round(float(wzc[m].mean()), 3),
                         measured_vx_m_s=round(float(vx_body[m].mean()), 3),
                         measured_wz_rad_s=round(float(np.gradient(yaw, dt)[m].mean()), 3))
summary['fell'] = bool(Z.min() < 0.06)
summary['min_base_height_m'] = round(float(Z.min()), 3)
summary['final_state'] = rows[-1]['state']
json.dump(summary, open(OUT / 'srs04_summary.json', 'w'), indent=2)
print(json.dumps(summary, indent=2))

import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(13, 5.2))
sc = ax[0].scatter(X, Y, c=t, s=3, cmap='viridis'); ax[0].set_aspect('equal'); ax[0].grid(alpha=.3)
ax[0].set_xlabel('x m'); ax[0].set_ylabel('y m'); ax[0].set_title('Base trajectory (colour = time s)'); fig.colorbar(sc, ax=ax[0])
for kl in keylog:
    if kl['key'] == 'Space':
        i = min(int(kl['tick']), len(X) - 1); ax[0].annotate('Space', (X[i], Y[i]), fontsize=7)
ax[1].plot(t, vxc, color='#3d8a6a', lw=1.5, label='commanded vx m/s (W/X)')
ax[1].plot(t, sm(vx_body), color='#3d8a6a', lw=1, ls='--', label='measured vx m/s (smoothed)')
ax[1].plot(t, wzc, color='#c8623d', lw=1.5, label='commanded wz rad/s (A/D)')
ax[1].plot(t, sm(np.gradient(yaw, dt)), color='#c8623d', lw=1, ls='--', label='measured wz rad/s (smoothed)')
for kl in keylog:
    ax[1].axvline(kl['time_s'], color='#bbb', lw=.5)
ax[1].set_xlabel('time s'); ax[1].grid(alpha=.3); ax[1].legend(fontsize=8)
ax[1].set_title('Keyboard commands vs simulated motion')
fig.suptitle('SRS-04: MuJoCo simulation driven by keyboard key codes (combined_model, velocity policy)')
fig.tight_layout(); fig.savefig(OUT / 'srs04_keyboard_drive.png', dpi=130)
