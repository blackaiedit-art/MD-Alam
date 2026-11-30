#!/usr/bin/env python3
"""Alam Visuals - v4 "Uninstall your past / Update your future" glitch edit (11.31 s, 9:16).

Matches the reference reel's structure and beat timing:
  0 - 7.33 s  black screen with 1-2 frame red / teal RGB-split glitch flashes of
              your footage on the song's hits, big "UNINSTALL YOUR PAST" in the middle
  7.33 - end  one slow black-and-white shot, fade in from black,
              "UPDATE YOUR Future" appears near the top

Media in MEDIA_DIR: my-video.mp4 (your clip), song.m4a (optional).
Usage: python3 glitch_edit.py [MEDIA_DIR] [OUT.mp4]
"""
import os, subprocess, sys, tempfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "media")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "exports", "alam-visuals_v4_glitch.mp4")
W, H, FPS = 1080, 1920, 30
FONTS = os.path.join(HERE, "..", "fonts")
ANTON = os.path.join(FONTS, "Anton-Regular.ttf")
SERIF = os.path.join(FONTS, "CormorantGaramond.ttf")
SCRIPT = os.path.join(FONTS, "KaushanScript-Regular.ttf")

PART1_FRAMES = 220                  # 7.333 s
TOTAL = 11.31
# frames (30 fps) where the reference flashes footage; everything else is black
FLASH = [8, 10, 11, 12, 14, 21, 22, 26, 27, 35, 40, 43, 45, 55, 56, 57, 59, 66, 67, 68, 71, 72, 80, 83, 85,
         88, 99, 100, 110, 113, 115, 121, 122, 124, 126, 127, 129, 134, 143, 144, 145, 150, 155, 160, 166,
         167, 169, 171, 172, 174, 179, 189, 190, 195, 200, 203, 205, 211, 212, 214, 216, 217, 219]

FLASH_SRC = (0.0, 16.0)             # part of your clip the flashes are taken from (sped up)
HERO_SRC = 16.0                     # start of the slow B&W shot in your clip
TEXT1 = ("UNINSTALL YOUR ", "PAST")
TEXT2 = ("UPDATE YOUR ", "Future")
RED, WHITE = "0xE0242E", "0xF2F2F2"


def run(cmd):
    subprocess.run(cmd, check=True)


def txt(tmp, key, s):
    p = os.path.join(tmp, key + ".txt")
    with open(p, "w") as f:
        f.write(s)
    return p


def main():
    src = os.path.join(MEDIA, "my-video.mp4")
    song = os.path.join(MEDIA, "song.m4a")
    tmp = tempfile.mkdtemp()
    try:
        fit = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
        a, b = FLASH_SRC
        speed = (b - a) / (PART1_FRAMES / FPS)
        base = f"trim={a}:{b},setpts=(PTS-STARTPTS)/{speed:.4f},fps={FPS},{fit},hue=s=0,eq=contrast=1.5:brightness=0.05"
        looks = {
            "red":  "colorchannelmixer=rr=1.25:gg=0.25:bb=0.3,rgbashift=rh=-18:bh=18,noise=alls=18:allf=t",
            "teal": "colorchannelmixer=rr=0.2:gg=1.05:bb=1.0,rgbashift=rh=16:gh=-8,noise=alls=18:allf=t",
        }
        frames = {}
        for k, look in looks.items():
            d = os.path.join(tmp, k)
            os.makedirs(d)
            run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", f"{base},{look}", "-frames:v", str(PART1_FRAMES),
                 "-q:v", "2", os.path.join(d, "%04d.jpg")])
            frames[k] = d
        black = os.path.join(tmp, "black.jpg")
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}", "-frames:v", "1", black])

        lst = os.path.join(tmp, "p1.txt")
        flash = set(FLASH)
        with open(lst, "w") as L:
            k = 0
            for i in range(PART1_FRAMES):
                if i in flash:
                    look = "red" if (k // 2) % 2 == 0 else "teal"
                    p = os.path.join(frames[look], f"{i + 1:04d}.jpg")
                    k += 1
                else:
                    p = black
                L.write(f"file '{p}'\nduration {1 / FPS:.6f}\n")
            L.write(f"file '{black}'\n")

        t1a, t1b = txt(tmp, "t1a", TEXT1[0]), txt(tmp, "t1b", TEXT1[1])
        # text fades in from the first hits, with a small jitter on flash frames
        jit = "+".join(f"eq(n\\,{n})" for n in FLASH)
        size1 = 92
        y1 = f"h*0.5-{size1}/2"
        alpha1 = "min(1\\,max(0.15\\,(t-0.25)/1.2))"
        dx = f"if({jit}\\,6\\,0)"
        part1 = os.path.join(tmp, "part1.mp4")
        # measure each word so the white and red parts sit centred as one line
        wa = measure(ANTON, TEXT1[0], size1, tmp)
        wb = measure(ANTON, TEXT1[1], size1, tmp)
        left = (W - (wa + wb)) // 2
        p1_vf = (f"drawtext=fontfile={ANTON}:textfile={t1a}:fontsize={size1}:fontcolor={WHITE}:"
                 f"x={left}+{dx}:y={y1}:alpha='{alpha1}',"
                 f"drawtext=fontfile={ANTON}:textfile={t1b}:fontsize={size1}:fontcolor={RED}:"
                 f"x={left + wa}+{dx}:y={y1}:alpha='{alpha1}'")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf",
             f"fps={FPS},{p1_vf},format=yuv420p", "-frames:v", str(PART1_FRAMES), "-c:v", "libx264", "-crf", "16",
             "-preset", "veryfast", "-r", str(FPS), part1])

        dur2 = round(TOTAL - PART1_FRAMES / FPS, 3)
        t2a, t2b = txt(tmp, "t2a", TEXT2[0]), txt(tmp, "t2b", TEXT2[1])
        s2a, s2b = 52, 74
        wa2 = measure(SERIF, TEXT2[0], s2a, tmp)
        wb2 = measure(SCRIPT, TEXT2[1], s2b, tmp)
        left2 = (W - (wa2 + wb2)) // 2
        y2 = int(H * 0.26)
        alpha2 = "min(1\\,max(0\\,(t-0.95)/0.35))"
        part2 = os.path.join(tmp, "part2.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(HERO_SRC), "-i", src, "-t", str(dur2 + 0.1), "-vf",
             f"fps={FPS},{fit},hue=s=0,eq=contrast=1.18:brightness=0.03:gamma=1.1,noise=alls=6:allf=t,"
             f"fade=t=in:st=0:d=0.3,"
             f"drawtext=fontfile={SERIF}:textfile={t2a}:fontsize={s2a}:fontcolor={WHITE}:"
             f"x={left2}:y={y2}+{s2b}*0.62-text_h:alpha='{alpha2}',"
             f"drawtext=fontfile={SCRIPT}:textfile={t2b}:fontsize={s2b}:fontcolor={RED}:"
             f"x={left2 + wa2}:y={y2}:alpha='{alpha2}',format=yuv420p",
             "-frames:v", str(round(dur2 * FPS)), "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
             "-r", str(FPS), "-an", part2])

        lst2 = os.path.join(tmp, "all.txt")
        with open(lst2, "w") as L:
            L.write(f"file '{part1}'\nfile '{part2}'\n")
        os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
        silent = OUT.replace(".mp4", "_no-audio.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst2, "-c:v", "libx264", "-crf", "17",
             "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", "-t", str(TOTAL), silent])
        print("no audio  :", silent)
        if os.path.exists(song):
            run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", song, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                 "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL), OUT])
            print("with song :", OUT)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def measure(font, text, size, tmp=None):
    """Rendered width in px of `text` (trailing spaces count)."""
    from PIL import ImageFont
    return int(round(ImageFont.truetype(font, size).getlength(text)))


if __name__ == "__main__":
    main()
