#!/usr/bin/env python3
"""Person matte video (white = speaker) with Apple Vision — for text-BEHIND-subject titles, rim glow, cut-out speakers.

    python3 person_matte.py in.mp4 work/matte.mov [--range 12.0 20.0] [--fps 30] [--quality accurate|balanced|fast]
                            [--smooth 3] [--feather 2] [--sheet work/matte.jpg]

Output: grayscale FFV1 .mov, same size/fps/length as the input (or the --range), frame-accurate with it.
--smooth N: temporal median-ish blend over N frames (kills edge flicker; 3 is good for talking heads, 1 = off).
--feather px: gaussian softening of the edge (in output pixels).
Use it in ffmpeg as a mask:   [fg][matte]alphamerge → overlay on top of the title layer  (see video-editor-pro/references/reference-styles.md).
Hair edges are soft by design; for titles behind a head keep the type big and partly covered, not 90 % hidden.
"""
import argparse, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.expanduser("~/.cache/vstudio/matte")


def matte_bin():
    src = os.path.join(HERE, "matte.swift")
    if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(src):
        os.makedirs(os.path.dirname(BIN), exist_ok=True)
        subprocess.run(["swiftc", "-O", src, "-o", BIN], check=True)
    return BIN


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--range", nargs=2, type=float)
    ap.add_argument("--fps", type=float, help="default: source fps")
    ap.add_argument("--quality", default="accurate", choices=["accurate", "balanced", "fast"])
    ap.add_argument("--smooth", type=int, default=3)
    ap.add_argument("--feather", type=float, default=2.0)
    ap.add_argument("--sheet")
    a = ap.parse_args()

    if a.fps is None:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                            "-of", "csv=p=0", a.src], capture_output=True, text=True).stdout.strip()
        n, d = r.splitlines()[0].strip().rstrip(",").split("/")   # DJI/iPhone files repeat the stream line
        a.fps = float(n) / float(d)

    tmp = tempfile.mkdtemp(prefix="matte_")
    fr, mt = os.path.join(tmp, "f"), os.path.join(tmp, "m")
    os.makedirs(fr)
    cut = ["-ss", str(a.range[0]), "-to", str(a.range[1])] if a.range else []
    subprocess.run(["ffmpeg", "-v", "error", *cut, "-i", a.src, "-vf", f"fps={a.fps}", "-q:v", "2",
                    os.path.join(fr, "%06d.jpg")], check=True)
    subprocess.run([matte_bin(), fr, mt, a.quality], check=True)

    vf = []
    if a.smooth > 1:
        vf.append(f"tmix=frames={a.smooth}")
    if a.feather > 0:
        vf.append(f"gblur=sigma={a.feather}")
    vf.append("format=gray")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-i", os.path.join(mt, "%06d.png"),
                    "-vf", ",".join(vf), "-c:v", "ffv1", a.out], check=True)
    if a.sheet:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.out, "-vf", "fps=1,scale=180:-1,tile=8x2",
                        "-frames:v", "1", a.sheet], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(a.out)


if __name__ == "__main__":
    sys.exit(main())
