#!/usr/bin/env python3
"""Records what the people of Neverdeep say, with Kokoro running on this PC.

    python3 tools/check_voices.py --takes takes.json
    python3 tools/record_voices.py takes.json <data/voices folder> <folder for the sound> [--at http://127.0.0.1:8881,...] [--most N]

One file a take: <folder>/<voice>/<line>.ogg. Anything already there is left alone, so it can be stopped and started again. The
people worth meeting, the enemies and Varenhold come first. The sound stays out of this repo.
"""
import json, os, subprocess, sys, threading, time, urllib.request, itertools

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = {a.split("=")[0]: a.split("=", 1)[-1] for a in sys.argv[1:] if a.startswith("--")}
takes, data, out = json.load(open(args[0])), args[1], args[2]
at = opt.get("--at", "http://127.0.0.1:8881").split(",")
v = json.load(open(os.path.join(data, "voices.json")))
voices = {x["id"]: x for x in v["voices"] + v["monsters"]}
foes = {x["id"] for x in v["monsters"]}
lines = {x["id"]: x for x in json.load(open(os.path.join(data, "lines.json")))["lines"]}


def turn(t):
    l = lines.get(t["line"])
    if l is None:
        return 0
    if t["voice"] in foes:
        return 1
    if l.get("region") == "valdmere-varenhold":
        return 2
    if l.get("region"):
        return 6
    # (somebody has to be able to say hello before anybody has a second thing to say)
    return {"greet": 3, "scared": 3, "bump": 3, "riding": 3, "swimming": 3, "passing": 4, "work": 4, "monster-player": 4}.get(l["when"], 5)


takes.sort(key=turn)
takes = takes[: int(opt.get("--most", len(takes)))]


def chain(e):
    """An effect as ffmpeg says it."""
    rate = 24000
    f, k = [], 1 + e.get("pitch", 0) / 100
    if abs(k - 1) > 1e-3:
        f.append(f"asetrate={rate * k:.0f},aresample={rate},atempo={1 / k:.4f}")
    s = "[0:a]" + (",".join(f) or "anull")
    c = e.get("copy")
    if c:
        k = 1 + c["pitch"] / 100
        s += f",asplit[a][b];[b]asetrate={rate * k:.0f},aresample={rate},atempo={1 / k:.4f},adelay={c['delay_ms']}:all=1,volume={c['gain_db']}dB[c];[a][c]amix=inputs=2:normalize=0"
    n = e.get("noise", {})
    if n.get("gain_db", -60) > -59:
        # (breath: the voice's own hiss, brought up)
        s += f",treble=g={max(2, 14 + n['gain_db'] / 3):.1f}:f=4500"
    if e.get("highpass_hz"):
        s += f",highpass=f={e['highpass_hz']}"
    if e.get("lowpass_hz"):
        s += f",lowpass=f={e['lowpass_hz']}"
    if e.get("drive"):
        d = 1 + e["drive"] * 5
        s += f",volume={d:.2f},asoftclip=type=tanh,volume={1 / d ** 0.7:.2f}"
    t = e.get("tremolo", {})
    if t.get("hz") and t.get("depth"):
        s += f",tremolo=f={t['hz']}:d={t['depth']}"
    r = e.get("reverb", {})
    if r.get("mix"):
        taps = [(29, 0.9), (43, 0.8), (67, 0.65), (101, 0.5), (149, 0.36), (211, 0.25)]
        n = [(d * min(2.0, 0.5 + r["seconds"] * 0.6), g * r["mix"]) for d, g in taps]
        s += f",apad=pad_dur={r['seconds'] * 0.5:.2f},aecho=1:1:{'|'.join('%.0f' % d for d, _ in n)}:{'|'.join('%.3f' % g for _, g in n)}"
    return s + ",silenceremove=start_periods=1:start_threshold=-50dB,loudnorm=I=-18:TP=-2:LRA=7,aresample=24000[o]"


todo = [t for t in takes if not os.path.exists(os.path.join(out, t["voice"], t["line"] + ".ogg"))]
print(f"{len(takes)} takes, {len(todo)} to record", flush=True)
nxt, lock, done, bad, began = iter(todo), threading.Lock(), [0], [0], time.time()


def work(url):
    while True:
        with lock:
            t = next(nxt, None)
        if t is None:
            return
        x = voices[t["voice"]]
        body = json.dumps({"model": "kokoro", "input": t["text"], "voice": x["kokoro"], "speed": x.get("speed", 1), "response_format": "wav"}).encode()
        for again in range(4):
            try:
                wav = urllib.request.urlopen(urllib.request.Request(url + "/v1/audio/speech", body, {"Content-Type": "application/json"}), timeout=120).read()
                p = os.path.join(out, t["voice"], t["line"] + ".ogg")
                os.makedirs(os.path.dirname(p), exist_ok=True)
                q = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "-", "-filter_complex", chain(x.get("effect", {})), "-map", "[o]", "-ac", "1", "-c:a", "libvorbis", "-q:a", "3", "-f", "ogg", p + ".part"], input=wav, capture_output=True)
                if q.returncode:
                    raise RuntimeError(q.stderr.decode()[-300:])
                os.replace(p + ".part", p)
                break
            except Exception as e:
                if again == 3:
                    bad[0] += 1
                    print(f"left out {t['voice']}/{t['line']}: {e}", flush=True)
                time.sleep(2 + again * 4)
        with lock:
            done[0] += 1
            if done[0] % 100 == 0:
                s = time.time() - began
                print(f"{done[0]} of {len(todo)}, {s / 60:.0f} min, {s / done[0] * (len(todo) - done[0]) / 60:.0f} min to go, {bad[0]} left out", flush=True)


ts = [threading.Thread(target=work, args=(u,)) for u in at for _ in range(int(opt.get("--each", 2)))]
[t.start() for t in ts]
[t.join() for t in ts]
print("done", flush=True)
