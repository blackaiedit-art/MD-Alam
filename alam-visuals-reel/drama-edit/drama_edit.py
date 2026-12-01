#!/usr/bin/env python3
"""Emotional drama edit (9:16) that follows a reference reel shot by shot.

Each SHOT takes a piece of one of your clips, crops it to 9:16 around the subject
(optionally zoomed), and stretches or squeezes it to the reference shot's length.
Straight cuts, soft glow grade, the song underneath.

MEDIA_DIR: A.mp4 B.mp4 C.mp4 (your clips), song.m4a (optional).
Usage: python3 drama_edit.py MEDIA_DIR OUT.mp4
"""
import os, subprocess, sys, tempfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "media")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "exports", "drama-edit.mp4")
W, H, FPS, TOTAL = 1080, 1920, 30, 14.79

# length on the timeline (s), clip, clip_in, clip_out, crop centre x, crop centre y, zoom
SHOTS = [
    (0.77, "A", 0.00, 0.77, 0.60, 0.5, 1.00),   # smiling face, hand on cheek
    (2.36, "A", 1.58, 3.92, 0.55, 0.5, 1.00),   # garden, she talks to him
    (1.60, "B", 0.00, 1.04, 0.30, 0.40, 1.15),  # crying eyes, extreme close-up
    (1.17, "C", 0.00, 0.58, 0.24, 0.40, 1.15),  # crying eyes, second angle
    (3.10, "B", 1.04, 3.75, 0.72, 0.5, 1.00),   # night, hand on the glass, she looks up
    (1.25, "B", 3.75, 5.00, 0.40, 0.5, 1.00),   # couple, night
    (1.55, "C", 3.45, 5.00, 0.52, 0.5, 1.00),   # embrace
    (2.27, "A", 3.92, 5.05, 0.36, 0.36, 1.55),  # worried eyes, close
    (0.72, "A", 0.77, 1.49, 0.60, 0.5, 1.00),   # back to the smiling face
]
GRADE = ("eq=contrast=1.07:saturation=1.12:gamma=0.98,unsharp=5:5:0.7,"
         "format=gbrp,split[a][b];[b]gblur=sigma=22[g];[a][g]blend=all_mode=screen:all_opacity=0.16,"
         "vignette=PI/6,noise=alls=4:allf=t")


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    tmp = tempfile.mkdtemp()
    try:
        segs = []
        for i, (dur, clip, cin, cout, cx, cy, zoom) in enumerate(SHOTS):
            speed = (cout - cin) / dur
            ch, cw = f"ih/{zoom}", f"ih/{zoom}*9/16"
            crop = (f"crop={cw}:{ch}:min(max(0\\,iw*{cx}-({cw})/2)\\,iw-({cw})):"
                    f"min(max(0\\,ih*{cy}-({ch})/2)\\,ih-({ch}))")
            vf = (f"trim={cin}:{cout},setpts=(PTS-STARTPTS)/{speed:.4f},fps={FPS},{crop},"
                  f"scale={W}:{H}:flags=lanczos,setsar=1,{GRADE},format=yuv420p")
            out = os.path.join(tmp, f"s{i:02d}.mp4")
            run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(MEDIA, clip + ".mp4"), "-vf", vf,
                 "-frames:v", str(round(dur * FPS)), "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
                 "-r", str(FPS), "-an", out])
            segs.append(out)
        lst = os.path.join(tmp, "l.txt")
        with open(lst, "w") as L:
            L.writelines(f"file '{s}'\n" for s in segs)
        os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
        silent = OUT.replace(".mp4", "_no-audio.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-crf", "17",
             "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", str(TOTAL), silent])
        print("no audio  :", silent)
        song = os.path.join(MEDIA, "song.m4a")
        if os.path.exists(song):
            run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", song, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                 "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL), OUT])
            print("with song :", OUT)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
