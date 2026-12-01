#!/usr/bin/env python3
"""Alam Visuals - one-word-per-beat mood edit (16.37 s, 9:16) in the style of the reference reel.

Structure (matches the reference):
  5 shots on a cold, desaturated grey-sky grade, a short dip to black between shots,
  one small lowercase serif word at the top on each beat, emoji row on the last shot.

MEDIA_DIR: clip1.mp4 (walking), clip2.mp4 (close-up / glasses), clip3.mp4 (hand on head),
           song.m4a (optional). Edit SHOTS and WORDS below.
Usage: python3 word_edit.py MEDIA_DIR OUT.mp4
"""
import os, subprocess, sys, tempfile, shutil
from PIL import Image, ImageFont, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "media")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "exports", "alam-visuals_word-edit.mp4")
W, H, FPS, TOTAL = 1080, 1920, 30, 16.37
SERIF = os.path.join(HERE, "..", "fonts", "CormorantGaramond.ttf")
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

# start, end (final timeline), clip, clip_in, clip_out, crop centre x (0..1, or (from, to) to pan), zoom, darkness
SHOTS = [
    (0.00, 5.00, "clip1", 0.00, 5.00, (0.47, 0.72), 1.00, 0.00),   # walking (crop follows him)
    (5.00, 7.15, "clip3", 1.20, 3.35, 0.48, 1.30, 0.00),   # hand on head
    (7.15, 10.70, "clip2", 0.60, 3.40, 0.55, 1.00, 0.00),  # close-up, hand to glasses
    (10.70, 13.05, "clip3", 2.90, 5.05, 0.48, 1.30, 0.00), # looking down
    (13.05, 16.10, "clip3", 0.00, 1.20, 0.50, 1.30, 0.07), # darker, hand rising to the head
]
WORDS = [  # start, end, word
    (0.45, 0.95, "age"), (0.95, 1.95, "19"), (1.95, 2.45, "20"), (2.45, 2.95, "21"), (2.95, 3.45, "22"),
    (3.45, 3.95, "and"), (3.95, 4.85, "25"), (5.15, 5.45, "isn't"), (5.45, 5.95, "easy"),
    (5.95, 6.95, "darling"), (6.95, 7.45, "you"), (7.45, 7.95, "focus"), (7.95, 8.95, "money"),
    (8.95, 9.45, "your"), (9.45, 10.55, "career"), (10.95, 11.45, "love"), (11.45, 11.95, "a"),
    (11.95, 12.85, "scam"),
]
EMOJI = ("💸❤️⌛", 13.35, 16.37)
WORD_COLOR = "0x262626"
WORD_SIZE = 70
WORD_Y = 0.12
GRADE = ("eq=saturation=0.42:contrast=1.08:brightness=-0.01,colorbalance=bs=0.035:bm=0.02:rs=-0.02,"
         "unsharp=5:5:0.6,vignette=PI/5,noise=alls=6:allf=t+u")
FADE = 0.22


def run(cmd):
    subprocess.run(cmd, check=True)


def emoji_png(text, path, height=86):
    f = ImageFont.truetype(EMOJI_FONT, 109)
    tmp = Image.new("RGBA", (180 * len(text), 160), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((10, 10), text, font=f, embedded_color=True)
    tmp = tmp.crop(tmp.getbbox())
    s = height / tmp.height
    tmp.resize((int(tmp.width * s), height), Image.LANCZOS).save(path)


def main():
    tmp = tempfile.mkdtemp()
    try:
        segs = []
        for i, (a, b, clip, cin, cout, cx, zoom, dark) in enumerate(SHOTS):
            dur = round(b - a, 3)
            speed = (cout - cin) / dur
            src = os.path.join(MEDIA, clip + ".mp4")
            # 9:16 crop around the subject, optional zoom, upscale to 1080x1920
            ch = f"ih/{zoom}"
            cw = f"ih/{zoom}*9/16"
            if isinstance(cx, tuple):
                cx = f"({cx[0]}+({cx[1]}-{cx[0]})*t/{dur})"
            crop = f"crop={cw}:{ch}:min(max(0\\,iw*{cx}-({cw})/2)\\,iw-({cw})):(ih-{ch})/2"
            fi = "fade=t=in:st=0:d=0.45" if i == 0 else f"fade=t=in:st=0:d={FADE}"
            vf = (f"trim={cin}:{cout},setpts=(PTS-STARTPTS)/{speed:.4f},fps={FPS},{crop},"
                  f"scale={W}:{H}:flags=lanczos,setsar=1,{GRADE},eq=brightness={-dark}:gamma={1 - dark},"
                  f"{fi},fade=t=out:st={dur - FADE:.3f}:d={FADE},format=yuv420p")
            out = os.path.join(tmp, f"s{i}.mp4")
            run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", vf, "-frames:v", str(round(dur * FPS)),
                 "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-r", str(FPS), "-an", out])
            segs.append(out)
        # black tail to the song's end
        tail = round(TOTAL - SHOTS[-1][1], 3)
        out = os.path.join(tmp, "tail.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}:d={tail}",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", out])
        segs.append(out)
        lst = os.path.join(tmp, "l.txt")
        with open(lst, "w") as L:
            L.writelines(f"file '{s}'\n" for s in segs)
        joined = os.path.join(tmp, "joined.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])

        # words
        draws = []
        for k, (a, b, w) in enumerate(WORDS):
            p = os.path.join(tmp, f"w{k}.txt")
            open(p, "w").write(w)
            draws.append(f"drawtext=fontfile={SERIF}:textfile={p}:fontsize={WORD_SIZE}:fontcolor={WORD_COLOR}:"
                         f"x=(w-text_w)/2:y=h*{WORD_Y}-text_h/2:enable='between(t\\,{a}\\,{b - 0.001})'")
        em = os.path.join(tmp, "emoji.png")
        emoji_png(EMOJI[0], em)
        ea, eb = EMOJI[1], EMOJI[2]
        fc = (f"[0:v]{','.join(draws)}[v0];"
              f"[v0][1:v]overlay=x=(W-w)/2:y=H*{WORD_Y}-h/2:enable='between(t\\,{ea}\\,{eb})',format=yuv420p[v]")
        os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
        silent = OUT.replace(".mp4", "_no-audio.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-i", joined, "-loop", "1", "-i", em, "-filter_complex", fc,
             "-map", "[v]", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
             "-r", str(FPS), "-movflags", "+faststart", "-t", str(TOTAL), silent])
        print("no audio  :", silent)
        song = os.path.join(MEDIA, "song.m4a")
        if os.path.exists(song):
            run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", song, "-map", "0:v", "-map", "1:a",
                 "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL), OUT])
            print("with song :", OUT)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
