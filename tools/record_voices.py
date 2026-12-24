#!/usr/bin/env python3
"""Records what the people of Neverdeep say, with Hearth Voice Studio running on this PC.

    python3 tools/check_voices.py --takes takes.json
    python3 tools/record_voices.py takes.json <data/voices folder> <folder for the sound> [--most N]

Voice Studio's address and key are the ones Hearth Engine uses (~/.config/hearth-engine/settings.ini, voice/server and
voice/apiKey): read here, sent only to it, never shown. Each voice is designed once from voices.json's `design`, saying one of
its own lines, and kept in Voice Studio as "Neverdeep <id>", so it's the same person in every take.

One file a take: <folder>/<voice>/<line>.ogg. Anything already there is left alone, so it can be stopped and started again. The
people worth meeting, the enemies and Varenhold come first. The sound stays out of this repo.
"""
import json, os, subprocess, sys, threading, time, urllib.request, itertools

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = {a.split("=")[0]: a.split("=", 1)[-1] for a in sys.argv[1:] if a.startswith("--")}
takes, data, out = json.load(open(args[0])), args[1], args[2]
ini, part = {}, ""
for l in open(os.path.expanduser("~/.config/hearth-engine/settings.ini")):
    l = l.strip()
    if l.startswith("["):
        part = l.strip("[]").lower()
    elif "=" in l:
        k, x = l.split("=", 1)
        ini[(part + "/" if part and part != "general" else "") + k.strip().replace("\\", "/")] = x.strip()
KEY = ini.get("voice/apiKey", "")
STUDIO = opt.get("--at", "http://127.0.0.1:8890")


def studio(path, body=None, wait=180):
    r = urllib.request.Request(STUDIO + path, None if body is None else json.dumps(body).encode(), {"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    return urllib.request.urlopen(r, timeout=wait).read()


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
    # (whatever rate it came at)
    f, k = [], 1 + e.get("pitch", 0) / 100
    if abs(k - 1) > 1e-3:
        f.append(f"asetrate={rate * k:.0f},aresample={rate},atempo={1 / k:.4f}")
    s = f"[0:a]aresample={rate}," + (",".join(f) or "anull")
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
gone = [False]


# each voice made once (the ones there already are used as they are)
have = json.loads(studio("/v1/audio/voices"))
have = {(x.get("name") or x.get("id") if isinstance(x, dict) else x): (x.get("id") if isinstance(x, dict) else x) for x in (have.get("voices", have) if isinstance(have, dict) else have)}
made = {}
for vid in dict.fromkeys(t["voice"] for t in todo):
    name = "Neverdeep " + vid.replace("-", " ")
    if name not in have:
        own = sorted((t["text"] for t in takes if t["voice"] == vid), key=lambda x: abs(len(x) - 110))
        have[name] = json.loads(studio("/api/voices/design", {"name": name, "description": voices[vid]["design"], "language": "en", "text": own[0]}))["id"]
        print("made", name, voices[vid]["design"], flush=True)
    made[vid] = have[name]
began = time.time()


def work():
    while True:
        with lock:
            t = next(nxt, None)
        if t is None:
            return
        # (the graphics card is a game's while one's running: Voice Studio's restarted, which lets go of its 2.5 GB, unless it's
        # busy with work of its owner's)
        while any(subprocess.run(["pgrep", "-x", g], capture_output=True).returncode == 0 for g in ("region_view", "gamescope", "neverdeep")):
            if not gone[0]:
                gone[0] = True
                try:
                    jobs = json.loads(studio("/api/jobs", wait=10))
                    jobs = jobs.get("jobs", jobs) if isinstance(jobs, dict) else jobs
                    if not any(j.get("state", j.get("status")) in ("running", "queued", "waiting") for j in jobs):
                        subprocess.run(["systemctl", "--user", "restart", "hearth-voice-studio.service"], timeout=60)
                except Exception as e:
                    print("couldn't let go of the graphics card:", e, flush=True)
            time.sleep(3)
        gone[0] = False
        x = voices[t["voice"]]
        body = {"input": t["text"], "voice": made[t["voice"]], "speed": x.get("speed", 1), "language": "en", "response_format": "wav"}
        for again in range(4):
            try:
                wav = studio("/v1/audio/speech", body)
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


ts = [threading.Thread(target=work) for _ in range(int(opt.get("--each", 1)))]
[t.start() for t in ts]
[t.join() for t in ts]
print("done", flush=True)
