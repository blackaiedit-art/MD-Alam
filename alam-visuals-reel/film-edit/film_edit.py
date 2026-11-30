#!/usr/bin/env python3
"""Alam Visuals - v3 "Golden Hour Film" (about 15 s, 9:16, no audio).

Different from v2 (fast black-and-white beat edit): warm colour grade,
slow push-ins, soft dissolves, cinema bars, movie-style Hindi subtitles,
an opening "ALAM VISUALS presents" card and an end title card.

Media: MEDIA_DIR with A-shadow, C-sky, D-walk, E-details, F-face, G-hero,
H-closeup (.png .jpg .webp .mp4 .mov). Edit CLIPS to change order, timing,
framing or the subtitle lines.

Usage: python3 film_edit.py [MEDIA_DIR] [OUT.mp4]
"""
import os, subprocess, sys, tempfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "media")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "exports", "alam-visuals_v3_golden-film.mp4")
W, H, FPS = 1080, 1920, 30
XF = 0.45                      # dissolve length (s)
BAR = int(H * 0.10)            # cinema bar height
FONTS = os.path.join(HERE, "..", "fonts")
SERIF_IT = os.path.join(FONTS, "CormorantGaramond-Italic.ttf")
SERIF = os.path.join(FONTS, "CormorantGaramond.ttf")

# kind/name, seconds, zoom_from, zoom_to, x(0..1), y(0..1), subtitle (bottom bar)
CLIPS = [
    ("card:open",  1.6, 0, 0, 0, 0, ""),
    ("A-shadow",   2.2, 1.00, 1.08, 0.50, 0.40, "Log meri parchhai dekh kar andaaza lagate the…"),
    ("F-face",     2.2, 1.10, 1.00, 0.55, 0.35, "…par asli kahani toh ab shuru hui hai."),
    ("D-walk",     2.0, 1.00, 1.07, 0.40, 0.50, "Har kadam apna."),
    ("E-details",  1.8, 1.06, 1.16, 0.40, 0.75, "Har raasta khud ka."),
    ("C-sky",      2.2, 1.14, 1.00, 0.45, 0.25, "Roshni ne mujhe nahi chuna…"),
    ("G-hero",     2.2, 1.00, 1.09, 0.50, 0.45, "…maine roshni ko chuna."),
    ("H-closeup",  2.6, 1.00, 1.12, 0.45, 0.40, "Pehle parchhai. Phir main."),
    ("card:end",   2.2, 0, 0, 0, 0, ""),
]
TRANSITION = {8: "fadeblack"}     # index of incoming clip -> xfade type (default "fade" = dissolve)

GRADE = ("colorbalance=rs=0.05:gs=0.015:bs=-0.06:rm=0.03:bm=-0.03:rh=0.04:bh=-0.05,"
         "eq=contrast=1.07:saturation=1.12:gamma=0.97,vignette=PI/4.5,noise=alls=5:allf=t+u")


def run(cmd):
    subprocess.run(cmd, check=True)


def find(name):
    for e in ("mp4", "mov", "webm", "png", "jpg", "jpeg", "webp"):
        p = os.path.join(MEDIA, f"{name}.{e}")
        if os.path.exists(p):
            return p
    return None


def txt(tmp, key, s):
    p = os.path.join(tmp, f"{key}.txt")
    with open(p, "w") as f:
        f.write(s)
    return p


def render_clip(i, clip, tmp):
    name, dur, z0, z1, cx, cy, _ = clip
    n = round(dur * FPS)
    out = os.path.join(tmp, f"c{i:02d}.mp4")
    enc = ["-frames:v", str(n), "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), "-an", out]
    if name == "card:open":
        a, b = txt(tmp, "o1", "ALAM VISUALS"), txt(tmp, "o2", "presents")
        vf = (f"drawtext=fontfile={SERIF}:textfile={a}:fontsize=64:fontcolor=0xF1E3C8:x=(w-text_w)/2:y=h*0.47-text_h:"
              f"alpha='min(1\\,t/0.5)',"
              f"drawtext=fontfile={SERIF_IT}:textfile={b}:fontsize=44:fontcolor=0xC9B38E:x=(w-text_w)/2:y=h*0.49:"
              f"alpha='min(1\\,max(0\\,(t-0.35)/0.5))'")
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}:d={dur}", "-vf", vf] + enc)
        return out
    if name == "card:end":
        a, b = txt(tmp, "e1", "PEHLE PARCHHAI,"), txt(tmp, "e2", "PHIR MAIN")
        c = txt(tmp, "e3", "Alam Visuals")
        vf = (f"drawtext=fontfile={SERIF}:textfile={a}:fontsize=74:fontcolor=0xF1E3C8:x=(w-text_w)/2:y=h*0.44-text_h:"
              f"alpha='min(1\\,t/0.6)',"
              f"drawtext=fontfile={SERIF}:textfile={b}:fontsize=74:fontcolor=0xF1E3C8:x=(w-text_w)/2:y=h*0.455:"
              f"alpha='min(1\\,t/0.6)',"
              f"drawbox=x=(iw-120)/2:y=ih*0.535:w=120:h=2:color=0xC9B38E@0.8:t=fill,"
              f"drawtext=fontfile={SERIF_IT}:textfile={c}:fontsize=42:fontcolor=0xC9B38E:x=(w-text_w)/2:y=h*0.56:"
              f"alpha='min(1\\,max(0\\,(t-0.5)/0.6))'")
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}:d={dur}", "-vf", vf] + enc)
        return out
    src = find(name)
    if not src:
        m = txt(tmp, f"m{i}", f"{name}  MEDIA MISSING")
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x2a2118:s={W}x{H}:r={FPS}:d={dur}",
             "-vf", f"drawtext=fontfile={SERIF}:textfile={m}:fontsize=56:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2"] + enc)
        return out
    still = src.rsplit(".", 1)[1].lower() in ("png", "jpg", "jpeg", "webp")
    inp = ["-loop", "1", "-framerate", str(FPS), "-t", str(dur + 0.2), "-i", src] if still else ["-i", src]
    pre = "" if still else f"tpad=stop_mode=clone:stop_duration={dur},"
    bw, bh = int(W * 1.5), int(H * 1.5)
    vf = (f"{pre}scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},setsar=1,fps={FPS},"
          f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)*{cx}':y='(ih-ih/zoom)*{cy}':d=1:s={W}x{H}:fps={FPS},"
          f"{GRADE},format=yuv420p")
    run(["ffmpeg", "-v", "error", "-y"] + inp + ["-vf", vf] + enc)
    return out


def main():
    tmp = tempfile.mkdtemp()
    try:
        files = [render_clip(i, c, tmp) for i, c in enumerate(CLIPS)]
        # clip start times on the final timeline (each dissolve overlaps XF seconds)
        starts, t = [], 0.0
        for i, c in enumerate(CLIPS):
            starts.append(t)
            t += c[1] - XF
        total = round(t + XF, 3)

        inputs = []
        for f in files:
            inputs += ["-i", f]
        fc, prev, acc = [], "[0:v]", CLIPS[0][1]
        for i in range(1, len(files)):
            off = round(acc - XF, 3)
            tr = TRANSITION.get(i, "fade")
            lab = f"[x{i}]"
            fc.append(f"{prev}[{i}:v]xfade=transition={tr}:duration={XF}:offset={off}{lab}")
            prev, acc = lab, acc + CLIPS[i][1] - XF

        # cinema bars over the photo clips only, plus subtitles inside the bottom bar
        first_photo, last_photo = starts[1], starts[-1] + XF
        en_bars = f"between(t\\,{first_photo:.3f}\\,{last_photo:.3f})"
        post = [f"drawbox=x=0:y=0:w=iw:h={BAR}:color=black:t=fill:enable='{en_bars}'",
                f"drawbox=x=0:y=ih-{BAR}:w=iw:h={BAR}:color=black:t=fill:enable='{en_bars}'"]
        for i, c in enumerate(CLIPS):
            if not c[6]:
                continue
            a = starts[i] + XF * 0.6
            b = starts[i] + c[1] - XF * 0.4
            p = txt(tmp, f"s{i}", c[6])
            post.append(f"drawtext=fontfile={SERIF_IT}:textfile={p}:fontsize=50:fontcolor=0xF6EEDF:"
                        f"x=(w-text_w)/2:y=h-{BAR}/2-text_h/2:"
                        f"alpha='min(1\\,(t-{a:.3f})/0.25)*min(1\\,({b:.3f}-t)/0.25)':enable='between(t\\,{a:.3f}\\,{b:.3f})'")
        fc.append(f"{prev}{','.join(post)},format=yuv420p[v]")

        os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
        run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc), "-map", "[v]",
             "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS),
             "-movflags", "+faststart", "-t", str(total), OUT])
        print(f"done: {OUT} ({total}s)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
