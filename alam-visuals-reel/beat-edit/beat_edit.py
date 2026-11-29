#!/usr/bin/env python3
"""Alam Visuals - "Pehle parchhai, phir main" v2 beat edit (12.5 s, 9:16).

21 straight cuts on the song's beats, black & white high-contrast grade,
lyric-style text (small white line + big red word), white-border inset frame
at 3.1 s and 6.0 s, slow push-ins, and an "Alam Visuals" title at the end.

Media: put 8 images or clips in MEDIA_DIR named
  A-shadow  B-collar  C-sky  D-walk  E-details  F-face  G-hero  H-closeup
(.png .jpg .webp .mp4 .mov). A missing one renders as a labelled card.
Audio: MEDIA_DIR/song.(m4a|mp3|wav|aac) - optional.

Usage: python3 beat_edit.py [MEDIA_DIR] [OUT.mp4]
Edit SHOTS and TEXTS below to change cuts, framing or words.
"""
import os, subprocess, sys, tempfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "media")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "exports", "alam-visuals_v2_beat-edit.mp4")
W, H, FPS, TOTAL = 1080, 1920, 30, 12.5
ANTON = os.path.join(HERE, "..", "fonts", "Anton-Regular.ttf")
INTER = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
if not os.path.exists(INTER):
    INTER = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# clip, start, end, zoom_from, zoom_to, x(0 left..1 right), y(0 top..1 bottom), inset
SHOTS = [
    ("A-shadow",  0.000, 0.467, 1.12, 1.00, 0.50, 0.40, False),
    ("B-collar",  0.467, 0.933, 1.60, 1.50, 0.35, 1.00, False),  # hand + bracelet
    ("D-walk",    0.933, 1.300, 1.00, 1.06, 0.50, 0.50, False),
    ("A-shadow",  1.300, 1.633, 1.50, 1.60, 0.50, 0.00, False),  # head silhouette
    ("F-face",    1.633, 2.100, 1.10, 1.00, 0.50, 0.40, False),
    ("C-sky",     2.100, 2.433, 1.50, 1.55, 0.41, 0.00, False),  # face + sky
    ("E-details", 2.433, 2.767, 1.00, 1.08, 0.50, 0.70, False),
    ("B-collar",  2.767, 3.100, 1.35, 1.30, 1.00, 0.00, False),  # face side
    ("C-sky",     3.100, 3.433, 1.00, 1.04, 0.50, 0.50, True),   # inset frame
    ("F-face",    3.433, 3.767, 1.60, 1.70, 0.83, 0.16, False),  # face tight
    ("D-walk",    3.767, 4.067, 1.50, 1.55, 1.00, 0.35, False),  # shadow on wall
    ("H-closeup", 4.067, 4.400, 1.50, 1.60, 0.00, 0.14, False),  # eye through fingers
    ("E-details", 4.400, 4.633, 1.40, 1.50, 0.33, 1.00, False),  # shoe tight
    ("G-hero",    4.633, 5.000, 1.08, 1.00, 0.50, 0.50, False),
    ("B-collar",  5.000, 5.333, 1.00, 1.05, 0.50, 0.50, False),
    ("C-sky",     5.333, 5.733, 1.15, 1.05, 0.30, 0.40, False),
    ("A-shadow",  5.733, 6.000, 1.00, 1.08, 0.60, 0.40, False),
    ("F-face",    6.000, 6.333, 1.00, 1.04, 0.50, 0.50, True),   # inset frame
    ("D-walk",    6.333, 6.767, 1.45, 1.50, 0.00, 0.00, False),  # upper body
    ("G-hero",    6.767, 9.400, 1.00, 1.12, 0.50, 0.45, False),  # hero hold
    ("H-closeup", 9.400, 12.500, 1.05, 1.18, 0.40, 0.40, False), # final close-up
]

# start, end, small white line, BIG RED WORD, vertical centre (0..1). Replace with the song's lyrics if you like.
TEXTS = [
    (0.000, 0.933, "pehle aati hai", "PARCHHAI", 0.56),
    (0.933, 2.100, "phir aata hoon", "MAIN", 0.56),
    (2.100, 3.100, "bheed jaisa", "NAHI", 0.56),
    (3.433, 4.400, "roshni bhi", "KHUD KI", 0.56),
    (4.633, 5.733, "rasta bhi", "APNA", 0.56),
    (6.767, 7.533, "parchhai ke peechhe", "KAUN?", 0.64),
    (7.533, 8.500, "parchhai ke peechhe", "MAIN", 0.64),
    (8.500, 9.400, "naam yaad rakhna", "ALAM", 0.64),
]
TITLE = ("Alam Visuals", 11.0, TOTAL, 0.74, 0.22)   # text, from, to, x, y (final clean title)
RED, WHITE, TITLE_COLOR = "0xD2141E", "0xF4F4F4", "0x151515"
BIG_SIZE, SMALL_SIZE, TITLE_SIZE = 150, 38, 46

GRADE = "hue=s=0,eq=contrast=1.32:brightness=-0.025:gamma=0.96,vignette=PI/5,noise=alls=7:allf=t+u"


def run(cmd):
    subprocess.run(cmd, check=True)


def find(name):
    for e in ("mp4", "mov", "webm", "png", "jpg", "jpeg", "webp"):
        p = os.path.join(MEDIA, f"{name}.{e}")
        if os.path.exists(p):
            return p
    return None


def seg(i, shot, tmp):
    name, a, b, z0, z1, cx, cy, inset = shot
    dur = round(b - a, 3)
    n = max(1, round(dur * FPS))
    out = os.path.join(tmp, f"s{i:02d}.mp4")
    src = find(name)
    enc = ["-frames:v", str(n), "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), "-an", out]
    if not src:
        txt = os.path.join(tmp, f"miss{i}.txt")
        open(txt, "w").write(f"{name}\nMEDIA MISSING")
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x1a1a1a:s={W}x{H}:r={FPS}:d={dur}",
             "-vf", f"drawtext=fontfile={INTER}:textfile={txt}:fontsize=64:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2:line_spacing=20"] + enc)
        return out, False
    still = src.rsplit(".", 1)[1].lower() in ("png", "jpg", "jpeg", "webp")
    inp = ["-loop", "1", "-framerate", str(FPS), "-t", str(dur + 0.2), "-i", src] if still else ["-i", src]
    pre = "" if still else f"tpad=stop_mode=clone:stop_duration={dur},"
    bw, bh = int(W * 1.5), int(H * 1.5)
    zp = (f"{pre}scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},setsar=1,fps={FPS},"
          f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)*{cx}':y='(ih-ih/zoom)*{cy}':d=1:s={W}x{H}:fps={FPS}")
    if inset:
        iw, ih = int(W * 0.70) // 2 * 2, int(H * 0.70) // 2 * 2
        fc = (f"[0:v]{zp},split[bg][fg];"
              f"[bg]scale={int(W*1.15)}:{int(H*1.15)},crop={W}:{H},boxblur=18:2,eq=brightness=-0.12[b];"
              f"[fg]scale={iw}:{ih},pad={iw+16}:{ih+16}:8:8:white[f];"
              f"[b][f]overlay=(W-w)/2:(H-h)/2,{GRADE},format=yuv420p[v]")
        run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", fc, "-map", "[v]"] + enc)
    else:
        run(["ffmpeg", "-v", "error", "-y"] + inp + ["-vf", f"{zp},{GRADE},format=yuv420p"] + enc)
    return out, True


def text_filters(tmp):
    f = []
    for k, (a, b, small, big, y) in enumerate(TEXTS):
        sp, bp = os.path.join(tmp, f"t{k}s.txt"), os.path.join(tmp, f"t{k}b.txt")
        open(sp, "w").write(small)
        open(bp, "w").write(big)
        en = f"between(t\\,{a}\\,{b - 0.001})"
        f.append(f"drawtext=fontfile={ANTON}:textfile={bp}:fontsize={BIG_SIZE}:fontcolor={RED}:"
                 f"shadowcolor=black@0.55:shadowx=0:shadowy=5:x=(w-text_w)/2:y=h*{y}-text_h/2:enable='{en}'")
        f.append(f"drawtext=fontfile={INTER}:textfile={sp}:fontsize={SMALL_SIZE}:fontcolor={WHITE}:"
                 f"shadowcolor=black@0.6:shadowx=0:shadowy=2:x=(w-text_w)/2:y=h*{y}-{BIG_SIZE}*0.62-text_h:enable='{en}'")
    t, a, b, x, y = TITLE
    tp = os.path.join(tmp, "title.txt")
    open(tp, "w").write(t)
    f.append(f"drawtext=fontfile={INTER}:textfile={tp}:fontsize={TITLE_SIZE}:fontcolor={TITLE_COLOR}:"
             f"x=w*{x}-text_w/2:y=h*{y}-text_h/2:alpha='min(1\\,(t-{a})/0.3)':enable='gte(t\\,{a})'")
    return ",".join(f)


def main():
    tmp = tempfile.mkdtemp()
    try:
        lst = os.path.join(tmp, "list.txt")
        missing = []
        with open(lst, "w") as L:
            for i, s in enumerate(SHOTS):
                p, ok = seg(i, s, tmp)
                if not ok:
                    missing.append(s[0])
                L.write(f"file '{p}'\n")
        joined = os.path.join(tmp, "joined.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
        os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
        song = next((os.path.join(MEDIA, f"song.{e}") for e in ("m4a", "mp3", "wav", "aac") if os.path.exists(os.path.join(MEDIA, f"song.{e}"))), None)
        vf = text_filters(tmp)
        base = ["ffmpeg", "-v", "error", "-y", "-i", joined]
        venc = ["-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart"]
        silent = OUT.replace(".mp4", "_no-audio.mp4")
        run(base + ["-vf", vf] + venc + ["-an", "-t", str(TOTAL), silent])
        if song:
            run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", song, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                 "-c:a", "aac", "-b:a", "192k", "-af", f"apad,afade=t=out:st={TOTAL-0.4}:d=0.4", "-t", str(TOTAL), OUT])
            print("with song :", OUT)
        print("no audio  :", silent)
        if missing:
            print("missing   :", ", ".join(sorted(set(missing))))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
