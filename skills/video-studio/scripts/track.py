#!/usr/bin/env python3
"""Motion tracks for attaching graphics to things in the shot (Apple Vision + numpy, no OpenCV).

    python3 track.py hands in.mov work/track_hands.json [--step 2]          # dominant hand: index tip, thumb, wrist, point/pinch
    python3 track.py face  in.mov work/track_face.json  [--step 2]          # face centre + size
    python3 track.py point in.mov work/track_pt.json --at 3.2 --xy 620 1180 [--box 70]   # any patch (logo, object, mic)

Output (output-frame pixels, 1080x1920 design space, every frame at the clip fps, smoothed, gaps interpolated):
    {"fps": 25, "w": 1080, "h": 1920, "frames": [{"t": 0.0, "x": .., "y": .., "s": .., "ok": true,
                                                   "index": [x, y], "thumb": [x, y], "wrist": [x, y], "point": bool, "pinch": bool}]}
Use in toolkit/fx3d.py: Track(path).at(t) -> dict (nearest frame), tracked(...) / hand_cards(...) effects.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.expanduser("~/.cache/vstudio")


def tool(name):
    src, binp = os.path.join(HERE, f"{name}.swift"), os.path.join(CACHE, name)
    if not os.path.exists(binp) or os.path.getmtime(binp) < os.path.getmtime(src):
        os.makedirs(CACHE, exist_ok=True)
        subprocess.run(["swiftc", "-O", src, "-o", binp], check=True)
    return binp


def probe(src):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                        "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().splitlines()[0]
    w, h, r = o.split(",")[:3]
    n, d = r.split("/")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                               capture_output=True, text=True).stdout.strip().splitlines()[0])
    return int(w), int(h), float(n) / float(d), dur


def frames(src, d, fps, step, width=540):
    os.makedirs(d, exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-vf", f"fps={fps / step},scale={width}:-2", "-q:v", "3",
                    os.path.join(d, "%06d.jpg")], check=True)
    return sorted(f for f in os.listdir(d) if f.endswith(".jpg"))


def smooth(arr, k=5):
    """median-of-k then EMA; NaN gaps linearly interpolated first"""
    a = np.array(arr, dtype=float)
    for c in range(a.shape[1]):
        col = a[:, c]; ok = ~np.isnan(col)
        if ok.sum() == 0:
            continue
        col[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), col[ok])
        pad = np.pad(col, k // 2, mode="edge")
        col = np.array([np.median(pad[i:i + k]) for i in range(len(col))])
        for i in range(1, len(col)):
            col[i] = col[i - 1] * 0.45 + col[i] * 0.55
        a[:, c] = col
    return a


def upsample(vals, step, n):
    """sampled every `step` frames -> every frame"""
    xs = np.arange(len(vals)) * step
    out = np.empty((n, vals.shape[1]))
    for c in range(vals.shape[1]):
        out[:, c] = np.interp(np.arange(n), xs, vals[:, c])
    return out


def run_hands(src, out, step):
    W, H, fps, dur = probe(src); n = int(round(dur * fps))
    tmp = tempfile.mkdtemp(prefix="hands_")
    fl = frames(src, tmp, fps, step)
    res = json.loads(subprocess.run([tool("hands"), tmp], capture_output=True, text=True, check=True).stdout)
    keys = ["indexTip", "thumbTip", "wrist", "middleTip", "indexMCP"]
    rows, flags = [], []
    for f in fl:
        hs = [h for h in res.get(f, []) if "indexTip" in h["pts"]]
        if not hs:
            rows.append([np.nan] * 10); flags.append((False, False, False)); continue
        h = max(hs, key=lambda h: h["conf"])
        P = {k: h["pts"].get(k) for k in keys}
        row = []
        for k in keys:
            row += [P[k][0], P[k][1]] if P[k] else [np.nan, np.nan]
        rows.append(row)
        wr, it, mt, th = P["wrist"], P["indexTip"], P["middleTip"], P["thumbTip"]
        d = lambda a, b: ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 if a and b else 0
        point = bool(wr and mt and d(it, wr) > 1.25 * max(1e-3, d(mt, wr)))
        pinch = bool(th and d(th, it) < 0.035)
        flags.append((True, point, pinch))
    sm = upsample(smooth(rows), step, n)
    fr = []
    for i in range(n):
        j = min(len(flags) - 1, i // step)
        ok, pt, pc = flags[j]
        r = sm[i]
        fr.append({"t": round(i / fps, 3), "ok": ok, "x": round(r[0] * 1080, 1), "y": round(r[1] * 1920, 1), "s": 0,
                   "index": [round(r[0] * 1080, 1), round(r[1] * 1920, 1)], "thumb": [round(r[2] * 1080, 1), round(r[3] * 1920, 1)],
                   "wrist": [round(r[4] * 1080, 1), round(r[5] * 1920, 1)], "point": pt, "pinch": pc})
    shutil.rmtree(tmp, ignore_errors=True)
    json.dump({"fps": fps, "w": 1080, "h": 1920, "frames": fr}, open(out, "w"))
    print(f"hands: {sum(1 for f in flags if f[0])}/{len(flags)} sampled frames with a hand -> {out}")


def run_face(src, out, step):
    W, H, fps, dur = probe(src); n = int(round(dur * fps))
    tmp = tempfile.mkdtemp(prefix="face_")
    fl = frames(src, tmp, fps, step)
    res = json.loads(subprocess.run([tool("faces"), tmp], capture_output=True, text=True, check=True).stdout)
    rows, oks = [], []
    for f in fl:
        b = max(res.get(f, []), key=lambda r: r[2] * r[3], default=None)
        rows.append([b[0] + b[2] / 2, b[1] + b[3] / 2, b[3]] if b else [np.nan] * 3); oks.append(b is not None)
    sm = upsample(smooth(rows, 7), step, n)
    fr = [{"t": round(i / fps, 3), "ok": oks[min(len(oks) - 1, i // step)], "x": round(sm[i][0] * 1080, 1),
           "y": round(sm[i][1] * 1920, 1), "s": round(sm[i][2] * 1920, 1)} for i in range(n)]
    shutil.rmtree(tmp, ignore_errors=True)
    json.dump({"fps": fps, "w": 1080, "h": 1920, "frames": fr}, open(out, "w"))
    print(f"face: {sum(oks)}/{len(oks)} sampled frames with a face -> {out}")


def run_point(src, out, at, xy, box):
    """block matching (SSD) on 270x480 gray frames, forward and backward from `at`"""
    W, H, fps, dur = probe(src); n = int(round(dur * fps))
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, 480, 270).astype(np.float32)
    n = len(F); k = 4.0                                    # design px per tracking px
    b = max(4, int(box / k / 2)); sr = 10
    i0 = min(n - 1, int(round(at * fps)))
    pos = np.full((n, 2), np.nan); pos[i0] = [xy[0] / k, xy[1] / k]
    tmpl = None

    def patch(img, x, y):
        x, y = int(round(x)), int(round(y))
        if x - b < 0 or y - b < 0 or x + b >= 270 or y + b >= 480:
            return None
        return img[y - b:y + b, x - b:x + b]

    for direction in (1, -1):
        tmpl = patch(F[i0], *pos[i0])
        x, y = pos[i0]
        i = i0 + direction
        while 0 <= i < n and tmpl is not None:
            best, bxy = 1e18, (x, y)
            for dy in range(-sr, sr + 1):
                for dx in range(-sr, sr + 1):
                    p = patch(F[i], x + dx, y + dy)
                    if p is None:
                        continue
                    e = float(((p - tmpl) ** 2).mean())
                    if e < best:
                        best, bxy = e, (x + dx, y + dy)
            x, y = bxy; pos[i] = [x, y]
            np_ = patch(F[i], x, y)
            if np_ is not None:
                tmpl = tmpl * 0.85 + np_ * 0.15             # slow template update (lighting / pose drift)
            i += direction
    sm = smooth(pos, 3)
    fr = [{"t": round(i / fps, 3), "ok": True, "x": round(sm[i][0] * k, 1), "y": round(sm[i][1] * k, 1), "s": box} for i in range(n)]
    json.dump({"fps": fps, "w": 1080, "h": 1920, "frames": fr}, open(out, "w"))
    print(f"point: tracked {n} frames from t={at} -> {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["hands", "face", "point"]); ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--step", type=int, default=2); ap.add_argument("--at", type=float, default=0.0)
    ap.add_argument("--xy", type=float, nargs=2); ap.add_argument("--box", type=float, default=70)
    a = ap.parse_args()
    if a.mode == "hands":
        run_hands(a.src, a.out, a.step)
    elif a.mode == "face":
        run_face(a.src, a.out, a.step)
    else:
        if not a.xy:
            sys.exit("--xy X Y required for point mode")
        run_point(a.src, a.out, a.at, a.xy, a.box)


if __name__ == "__main__":
    main()
