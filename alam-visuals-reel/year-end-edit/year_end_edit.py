#!/usr/bin/env python3
"""Alam Visuals - "Not the end of the year" dreamy year-end edit (17.72 s, 9:16).

0 - 2.8 s   standing/walking shot, big "THE END" in the middle, pops at 2.6 s
2.8 s - end hazy sunset double exposure of both clips with a moving light leak,
            2026 -> 2027 counter (365/365 GOODBYE -> WELCOME) on the left,
            scrolling "TheEndof ..." list on the right
Always      "NOT THE END OF THE YEAR" + emoji row top-left

MEDIA_DIR: A.mp4 (walking), B.mp4 (hand on head), song.m4a (optional).
Usage: python3 year_end_edit.py MEDIA_DIR OUT.mp4
"""
import os, subprocess, sys, tempfile, shutil
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "media")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "exports", "year-end-edit.mp4")
W, H, FPS, TOTAL = 1080, 1920, 30, 17.72
FONTS = os.path.join(HERE, "..", "fonts")
ANTON = os.path.join(FONTS, "Anton-Regular.ttf")
SERIF = os.path.join(FONTS, "CormorantGaramond.ttf")
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

TITLE = "NOT THE END OF THE YEAR"
TITLE_EMOJI = "😔🚬🥀"
END_WORDS = ["Hope", "Dreams", "Pain", "Love", "Trust", "Happiness", "Efforts", "Expectations", "Patience",
             "Innocence", "Friendship", "Loyalty", "FakeSmiles", "Waiting", "Regrets", "MyPast", "MyOldSelf",
             "aChapter", "Silence", "Loneliness", "Darkness", "Everything", "anEra 🖤"]
LIST_START, LIST_END = 3.6, 16.6
YEAR_FROM, YEAR_TO, YEAR_FLIP = "2026", "2027", 12.4
HAZE = ("format=gbrp,curves=all='0/0.10 0.5/0.55 1/0.97',"
        "colorbalance=rs=0.22:gs=0.08:bs=-0.18:rm=0.18:gm=0.06:bm=-0.15:rh=0.12:gh=0.05:bh=-0.14,"
        "eq=saturation=0.92,format=gbrp,split[a][b];[b]gblur=sigma=30[g];[a][g]blend=all_mode=screen:all_opacity=0.30,"
        "vignette=PI/6")


def run(cmd):
    subprocess.run(cmd, check=True)


def emoji_img(text, height):
    f = ImageFont.truetype(EMOJI_FONT, 109)
    tmp = Image.new("RGBA", (150 * len(text) + 40, 160), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((10, 10), text, font=f, embedded_color=True)
    tmp = tmp.crop(tmp.getbbox())
    s = height / tmp.height
    return tmp.resize((max(1, int(tmp.width * s)), height), Image.LANCZOS)


def text_img(text, font, fill, shadow=True, spacing=0):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    b = d.textbbox((0, 0), text, font=font)
    pad = 24
    img = Image.new("RGBA", (b[2] - b[0] + 2 * pad + spacing * len(text), b[3] - b[1] + 2 * pad), (0, 0, 0, 0))
    dd = ImageDraw.Draw(img)
    if spacing:
        x = pad
        for ch in text:
            dd.text((x - b[0], pad - b[1]), ch, font=font, fill=fill)
            x += dd.textlength(ch, font=font) + spacing
    else:
        dd.text((pad - b[0], pad - b[1]), text, font=font, fill=fill)
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sh.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.55)))
        out = Image.new("RGBA", img.size, (0, 0, 0, 0))
        out.alpha_composite(sh, (2, 3))
        out.alpha_composite(img)
        return out
    return img


def make_assets(tmp):
    a = {}
    # title + emoji, top-left
    t = text_img(TITLE, font_w(SERIF, 54, 600), (250, 246, 240), spacing=3)
    e = emoji_img(TITLE_EMOJI, 40)
    block = Image.new("RGBA", (t.width, t.height + e.height + 4), (0, 0, 0, 0))
    block.alpha_composite(t, (0, 0))
    block.alpha_composite(e, (int(t.width * 0.30), t.height - 6))
    a["title"] = save(block, tmp, "title.png")
    # THE END
    a["theend"] = save(text_img("THE END", ImageFont.truetype(ANTON, 150), (255, 255, 255)), tmp, "theend.png")
    # year: "202" + rolling last digit column (6 over 7)
    big = ImageFont.truetype(ANTON, 190)
    base = text_img(YEAR_FROM[:3], big, (238, 238, 238))
    col_from = text_img(YEAR_FROM[3], big, (214, 36, 46))
    col_to = text_img(YEAR_TO[3], big, (214, 36, 46))
    a["year_base"] = save(base, tmp, "year_base.png")
    a["d_from"] = save(col_from, tmp, "d_from.png")
    a["d_to"] = save(col_to, tmp, "d_to.png")
    small = font_w(INTER.format("SemiBold"), 26)
    a["lab_bye"] = save(text_img("365/365  GOODBYE", small, (235, 235, 235), spacing=2), tmp, "lab_bye.png")
    a["lab_hi"] = save(text_img("365/365  WELCOME", small, (235, 235, 235), spacing=2), tmp, "lab_hi.png")
    a["lab_new"] = save(text_img("A NEW BEGINNING", small, (235, 235, 235), spacing=2), tmp, "lab_new.png")
    a["base_w"], a["base_h"] = base.width, base.height
    # scrolling list
    lf = font_w(INTER.format("Medium"), 40)
    lines = [text_img(f"TheEndof{w}", lf, (250, 248, 244)) for w in END_WORDS]
    last_emoji = emoji_img("🥺🚬", 44)
    lh = 54
    lw = max(l.width for l in lines)
    lst = Image.new("RGBA", (lw, lh * len(lines) + 120), (0, 0, 0, 0))
    for i, l in enumerate(lines):
        lst.alpha_composite(l, ((lw - l.width) // 2, i * lh))
    lst.alpha_composite(last_emoji, ((lw - last_emoji.width) // 2, len(lines) * lh + 30))
    a["list"] = save(lst, tmp, "list.png")
    a["list_w"], a["list_h"] = lst.width, lst.height
    # moving warm light leak
    leak = Image.new("RGBA", (900, 900), (0, 0, 0, 0))
    m = Image.new("L", (900, 900), 0)
    ImageDraw.Draw(m).ellipse([150, 150, 750, 750], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(140))
    col = Image.new("RGBA", (900, 900), (255, 170, 90, 255))
    col.putalpha(m.point(lambda v: int(v * 0.85)))
    a["leak"] = save(col, tmp, "leak.png")
    # soft oval mask so the memory layer has no hard edges
    gm = Image.new("RGB", (880, 1533), (0, 0, 0))
    ImageDraw.Draw(gm).ellipse([110, 150, 770, 1380], fill=(255, 255, 255))
    a["ghost_mask"] = save(gm.filter(ImageFilter.GaussianBlur(120)), tmp, "ghost_mask.png")
    return a


def font_w(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def save(img, tmp, name):
    p = os.path.join(tmp, name)
    img.save(p)
    return p


def crop916(cx="0.5", zoom=1.0):
    ch, cw = f"ih/{zoom}", f"ih/{zoom}*9/16"
    return f"crop={cw}:{ch}:min(max(0\\,iw*{cx}-({cw})/2)\\,iw-({cw})):(ih-{ch})/2,scale={W}:{H}:flags=lanczos,setsar=1"


def main():
    tmp = tempfile.mkdtemp()
    try:
        A, B = os.path.join(MEDIA, "A.mp4"), os.path.join(MEDIA, "B.mp4")
        a = make_assets(tmp)
        # ---- background ----
        p1 = os.path.join(tmp, "p1.mp4")   # 0-3.2 (overlaps 0.4 for the dissolve)
        run(["ffmpeg", "-v", "error", "-y", "-i", A, "-vf",
             f"trim=0:3.2,setpts=PTS-STARTPTS,fps={FPS},{crop916('(0.47+0.04*t)')},{HAZE},format=yuv420p",
             "-frames:v", str(round(3.2 * FPS)), "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-an", p1])
        # part 2: B slowed, dissolving into A slowed, with a mirrored double exposure and a light leak
        d2 = round(TOTAL - 2.8, 3)
        p2 = os.path.join(tmp, "p2.mp4")
        fc = (f"[0:v]trim=0:5.05,setpts=(PTS-STARTPTS)/0.6,minterpolate=fps={FPS}:mi_mode=blend,{crop916('0.5', 1.25)}[b];"
              f"[1:v]trim=0.3:4.3,setpts=(PTS-STARTPTS)/0.55,minterpolate=fps={FPS}:mi_mode=blend,{crop916('(0.5+0.02*t)')}[a];"
              f"[b][a]xfade=transition=fade:duration=1.0:offset=7.4,tpad=stop_mode=clone:stop_duration=3,trim=0:{d2},setpts=PTS-STARTPTS[base];"
              f"[2:v]trim=0:5.05,setpts=(PTS-STARTPTS)/0.35,minterpolate=fps={FPS}:mi_mode=blend,hflip,{crop916('0.55', 1.15)},"
              f"tpad=stop_mode=clone:stop_duration=6,trim=0:{d2},setpts=PTS-STARTPTS[dbl];"
              f"[base]format=gbrp[bg];[dbl]format=gbrp[dg];[bg][dg]blend=all_mode=screen:all_opacity=0.42,{HAZE}[hz];"
              f"color=c=black:s={W}x{H}:r={FPS}:d={d2}[blk];[3:v]format=rgba,scale=1500:1500[lk];"
              f"[blk][lk]overlay=x='-700+500*sin(t/2.3)':y='-300+700*sin(t/3.1+1)':format=auto,format=gbrp[lkv];"
              f"[hz]format=gbrp[hzr];[hzr][lkv]blend=all_mode=screen:all_opacity=0.55")
        C1, C2 = os.path.join(MEDIA, "C1.mp4"), os.path.join(MEDIA, "C2.mp4")
        extra = []
        if os.path.exists(C1) and os.path.exists(C2):
            # memories of her, placed like the reference: (clip, in, out, start on final timeline, length,
            # x, y, width, strength)
            GHOSTS = [
                (C1, 0.80, 2.00, 5.5, 1.7, -60, 380, 900, 0.85),    # couple spinning, centre-left
                (C1, 3.40, 5.05, 6.8, 1.5, -260, 220, 1000, 1.00),  # her face, big, left
                (C1, 1.00, 2.40, 10.5, 1.9, 470, 260, 600, 1.00),   # couple embrace, small, top-right
                (C2, 1.96, 3.62, 14.6, 2.9, -170, 520, 880, 1.00),  # her in his arms, left, clearest
            ]
            fc += "[lit];"
            n = len(GHOSTS)
            fc += f"[{4 + n}:v]format=gbrp,split={n}" + "".join(f"[m{i}]" for i in range(n)) + ";"
            fc += f"color=c=black:s={W}x{H}:r={FPS}:d={d2}[cv0];"
            for i, (src, gin, gout, gstart, glen, gx, gy, gw, gk) in enumerate(GHOSTS):
                gh = int(gw * 1296 / 744) // 2 * 2
                speed = (gout - gin) / glen
                st = gstart - 2.8
                fc += (f"[{4 + i}:v]trim={gin}:{gout + 0.3},setpts=(PTS-STARTPTS)/{speed:.4f},"
                       f"minterpolate=fps={FPS}:mi_mode=blend,tpad=stop_mode=clone:stop_duration=2,trim=0:{glen},"
                       f"hue=s=0.35,eq=contrast=0.9:brightness=0.02,gblur=sigma=1.5,scale={gw}:{gh},setsar=1,format=gbrp[g{i}];"
                       f"[m{i}]scale={gw}:{gh}[mk{i}];[g{i}][mk{i}]blend=all_mode=multiply:shortest=1,"
                       f"colorlevels=romax={gk}:gomax={gk}:bomax={gk},"
                       f"fade=t=in:st=0:d=0.5,fade=t=out:st={glen - 0.5:.2f}:d=0.5,"
                       f"setpts=PTS-STARTPTS+{st:.2f}/TB[gg{i}];"
                       f"[cv{i}][gg{i}]overlay=x={gx}:y={gy}:eof_action=pass[cv{i + 1}];")
            fc += (f"[cv{n}]format=gbrp[mem];"
                   f"[lit][mem]blend=all_mode=screen:all_opacity=0.75,format=yuv420p[v]")
            extra = []
            for g in GHOSTS:
                extra += ["-i", g[0]]
            extra += ["-loop", "1", "-framerate", str(FPS), "-i", a["ghost_mask"]]
        else:
            fc += ",format=yuv420p[v]"
        run(["ffmpeg", "-v", "error", "-y", "-i", B, "-i", A, "-i", B, "-loop", "1", "-i", a["leak"]] + extra + [
             "-filter_complex", fc, "-map", "[v]", "-frames:v", str(round(d2 * FPS)), "-c:v", "libx264", "-crf", "16",
             "-preset", "veryfast", "-r", str(FPS), "-an", p2])
        bg = os.path.join(tmp, "bg.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-i", p1, "-i", p2, "-filter_complex",
             "[0:v][1:v]xfade=transition=fadewhite:duration=0.4:offset=2.8,format=yuv420p[v]", "-map", "[v]",
             "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-an", bg])

        # ---- overlays ----
        flip = YEAR_FLIP
        yx, yy = 40, 330
        bw = a["base_w"]
        dy = f"if(lt(t\\,{flip})\\,0\\,-min(1\\,(t-{flip})/0.35)*190)"
        lx = W - a["list_w"] - 30
        y0, y1 = H * 0.90, H * 0.90 - a["list_h"] + 90
        ly = f"{y0}-({y0}-({y1}))*min(1\\,max(0\\,(t-{LIST_START})/({LIST_END}-{LIST_START})))"
        fc = (
            "[0:v]format=rgba[v0];"
            # THE END: centred, gentle grow, pop at 2.55 s
            f"[1:v]format=rgba,scale=w='iw*(1+0.06*t+0.35*gte(t\\,2.55))':h=-1:eval=frame[te];"
            f"[v0][te]overlay=x=(W-w)/2:y=H*0.42-h/2:enable='between(t\\,0.15\\,2.8)'[v1];"
            # year counter
            f"[v1][2:v]overlay=x={yx}:y={yy}:enable='gte(t\\,2.9)'[v2];"
            f"[v2][3:v]overlay=x={yx + bw - 48}:y={yy}+{dy}:enable='gte(t\\,2.9)'[v3];"
            f"[v3][4:v]overlay=x={yx + bw - 48}:y={yy}+190+{dy}:enable='gte(t\\,2.9)'[v4];"
            f"[v4][5:v]overlay=x={yx + 8}:y={yy - 18}:enable='between(t\\,2.9\\,{flip})'[v5];"
            f"[v5][6:v]overlay=x={yx + 8}:y={yy - 18}:enable='gte(t\\,{flip})'[v6];"
            f"[v6][7:v]overlay=x={yx + 8}:y={yy + 236}:enable='gte(t\\,2.9)'[v7];"
            # scrolling list
            f"[v7][8:v]overlay=x={lx}:y='{ly}':enable='gte(t\\,{LIST_START})'[v8];"
            # title, always on
            f"[v8][9:v]overlay=x=22:y=40[v9];"
            "[v9]format=yuv420p[v]"
        )
        os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
        silent = OUT.replace(".mp4", "_no-audio.mp4")
        inputs = ["-i", bg]
        for k in ("theend", "year_base", "d_from", "d_to", "lab_bye", "lab_hi", "lab_new", "list", "title"):
            inputs += ["-loop", "1", "-framerate", str(FPS), "-i", a[k]]
        run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", fc, "-map", "[v]", "-c:v", "libx264",
             "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart",
             "-t", str(TOTAL), silent])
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
