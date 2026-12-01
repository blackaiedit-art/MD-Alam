#!/usr/bin/env python3
"""Romantic slow-motion couple edit (24.31 s, 9:16) following the reference trend reel.

Hand pull -> fast spin jump-cuts -> dip -> her close-up -> dip/hug -> his close-up ->
her close-up -> embrace -> long close-up ending. Soft bright warm grade with glow,
smooth slow motion (frame blending) and gentle push-ins.

MEDIA_DIR: A.mp4 B.mp4 (your vertical clips), song.m4a (optional).
Usage: python3 romance_edit.py MEDIA_DIR OUT.mp4
"""
import os, subprocess, sys, tempfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "media")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "exports", "romance-edit.mp4")
W, H, FPS, TOTAL = 1080, 1920, 30, 24.31

# length (s), clip, in, out, zoom_from, zoom_to, centre x, centre y, mirror
SHOTS = [(0.47, "A", 0.30, 0.80, 1.00, 1.04, 0.5, 0.5, False)]          # hand pull
# spin: 10 jump-cuts of 0.2 s, alternating punch-in
for k in range(10):
    a = 0.80 + 0.12 * k
    z = 1.00 if k % 2 == 0 else 1.10
    SHOTS.append((0.20, "A", a, a + 0.12, z, z + 0.02, 0.5, 0.45, False))
SHOTS += [
    (0.83, "A", 2.00, 2.40, 1.00, 1.05, 0.5, 0.45, False),   # dip
    (3.03, "A", 3.375, 5.05, 1.00, 1.10, 0.5, 0.40, False),  # her close-up, looking up
    (3.44, "B", 1.96, 3.62, 1.00, 1.08, 0.5, 0.45, False),   # dip / hug
    (2.83, "B", 3.625, 5.05, 1.05, 1.15, 0.5, 0.40, False),  # his close-up, looking down
    (3.00, "A", 3.375, 5.05, 1.20, 1.30, 0.5, 0.40, True),   # her close-up, other side
    (3.27, "B", 1.96, 3.62, 1.18, 1.25, 0.5, 0.40, True),    # embrace, closer, other side
    (5.44, "B", 0.00, 1.96, 1.00, 1.14, 0.5, 0.42, False),   # long ending close-up
]
GRADE = ("format=gbrp,curves=all='0/0.04 0.5/0.52 1/1',"
         "colorbalance=rh=0.03:gh=0.015:bh=-0.03:rs=0.01:bs=-0.01,eq=saturation=1.04:contrast=0.98,"
         "format=gbrp,split[a][b];[b]gblur=sigma=26[g];[a][g]blend=all_mode=screen:all_opacity=0.17,"
         "unsharp=5:5:0.5,vignette=PI/7")


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    tmp = tempfile.mkdtemp()
    try:
        segs = []
        for i, (dur, clip, cin, cout, z0, z1, cx, cy, mirror) in enumerate(SHOTS):
            speed = (cout - cin) / dur
            n = round(dur * FPS)
            smooth = ",minterpolate=fps=30:mi_mode=blend" if speed < 0.75 else f",fps={FPS}"
            flip = ",hflip" if mirror else ""
            bw, bh = int(W * 1.4), int(H * 1.4)
            # take a little extra source and pad the end so every shot has exactly n frames
            vf = (f"trim={cin}:{cout + 0.3},setpts=(PTS-STARTPTS)/{speed:.4f}{smooth}{flip},"
                  f"tpad=stop_mode=clone:stop_duration=2,"
                  f"scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},setsar=1,"
                  f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)*{cx}':y='(ih-ih/zoom)*{cy}':"
                  f"d=1:s={W}x{H}:fps={FPS},{GRADE},format=yuv420p")
            out = os.path.join(tmp, f"s{i:02d}.mp4")
            run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(MEDIA, clip + ".mp4"), "-vf", vf,
                 "-frames:v", str(n), "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-r", str(FPS),
                 "-an", out])
            segs.append(out)
        lst = os.path.join(tmp, "l.txt")
        with open(lst, "w") as L:
            L.writelines(f"file '{s}'\n" for s in segs)
        os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
        silent = OUT.replace(".mp4", "_no-audio.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf",
             f"fade=t=in:st=0:d=0.15,fade=t=out:st={TOTAL - 0.45:.2f}:d=0.45", "-c:v", "libx264", "-crf", "17",
             "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", str(TOTAL), silent])
        print("no audio  :", silent)
        song = os.path.join(MEDIA, "song.m4a")
        if os.path.exists(song):
            run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", song, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                 "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL), OUT])
            print("with song :", OUT)
    finally:
        if not os.environ.get("KEEP"):
            shutil.rmtree(tmp, ignore_errors=True)
        else:
            print("kept", tmp)


if __name__ == "__main__":
    main()
