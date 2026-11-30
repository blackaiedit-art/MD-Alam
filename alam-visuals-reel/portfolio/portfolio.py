#!/usr/bin/env python3
"""Portfolio video (25 s, 16:9, 1920x1080) in the style of the Alam Visuals portfolio template.

Scene A  0 - 10.6 s  dark green, big lime "PORTFOLIO", cut-out person with lime glow,
                     "Hi I am <name>", badge, professional summary card, skills list,
                     camera pushes in and back out
Scene B 10.9 - 16.4 s white, "Short-form Content edit", 4 vertical tiles (3 clips + person card)
Scene C 16.4 - 25 s  white, "Long-form Content edit", 2x2 grid (clips + mini portfolio)

MEDIA_DIR needs: person-cutout.png (transparent background), and either showcase.mp4 (one edit,
shown in every tile) or clip1.mp4 clip2.mp4 clip3.mp4,
music.m4a (optional). Edit the CONTENT block to change the name and text.

Usage: python3 portfolio.py MEDIA_DIR OUT.mp4
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------- CONTENT (edit me) ----------------
NAME = "Chirag Somaiya"
BADGE_NAME = "CHIRAG"
BADGE_TAG = "BY EDIT"
TOP_LEFT, TOP_MID, TOP_RIGHT = "AI Video Editor", "&", "Visual Storyteller"
SUMMARY = ("I create product ads, cinematic reels and AI-assisted videos. "
           "I use editing, colour and sound to tell stories for brands and creators.")
SKILLS = [("Motion Graphics", (214, 255, 62)), ("AI Visual Story", (56, 160, 255)),
          ("SaaS Animations", (79, 107, 255)), ("YouTube Videos", (192, 76, 255)), ("Branding", (255, 64, 64))]
SHORT_TITLE, LONG_TITLE = "Short-form Content edit", "Long-form Content edit"
# ----------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "media")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "exports", "portfolio.mp4")
W, H, FPS, TOTAL = 1920, 1080, 30, 25.0
FONTS = os.path.join(HERE, "..", "fonts")
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
LIME, LIME2, DARK = (214, 255, 62), (150, 205, 20), (4, 22, 6)
WHITE_BG = (243, 243, 247)


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def inter(w, size):
    return font(INTER.format(w), size)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def prog(t, a, b):
    return ease((t - a) / (b - a)) if b > a else float(t >= a)


def rounded_mask(size, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], r, fill=255)
    return m


def with_alpha(img, a):
    if a >= 0.999:
        return img
    img = img.copy()
    al = img.getchannel("A").point(lambda v: int(v * a))
    img.putalpha(al)
    return img


def paste(dst, src, x, y, alpha=1.0):
    if alpha <= 0.001:
        return
    dst.alpha_composite(with_alpha(src, alpha), (int(round(x)), int(round(y))))


# ---------------- static assets ----------------
def make_bg(size, center=(0.5, 0.42)):
    w, h = size
    small = Image.new("RGB", (192, 108))
    px = small.load()
    for y in range(108):
        for x in range(192):
            dx, dy = x / 192 - center[0], (y / 108 - center[1]) * 0.8
            d = min(1.0, (dx * dx + dy * dy) ** 0.5 * 1.7)
            k = (1 - d) ** 1.6
            px[x, y] = (int(4 + 18 * k), int(16 + 70 * k), int(5 + 16 * k))
    return small.resize((w, h), Image.BICUBIC).convert("RGBA")


def make_portfolio_text():
    f = font(os.path.join(FONTS, "Anton-Regular.ttf"), 600)
    txt = "PORTFOLIO"
    box = f.getbbox(txt)
    tw, th = box[2] - box[0], box[3] - box[1]
    target_w = 1640
    f = font(os.path.join(FONTS, "Anton-Regular.ttf"), int(600 * target_w / tw))
    box = f.getbbox(txt)
    tw, th = box[2] - box[0], box[3] - box[1]
    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).text((-box[0], -box[1]), txt, font=f, fill=255)
    grad = Image.new("RGBA", (tw, th))
    gp = grad.load()
    for y in range(th):
        k = y / th
        r = int(228 + (150 - 228) * min(1, k * 1.2))
        g = int(255 + (205 - 255) * min(1, k * 1.2))
        b = int(77 + (20 - 77) * min(1, k * 1.2))
        a = 255 if k < 0.55 else int(255 * max(0.0, 1 - (k - 0.55) / 0.45) ** 1.3)
        for x in range(tw):
            gp[x, y] = (r, g, b, a)
    out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    out.paste(grad, (0, 0), mask)
    return out


def make_person(cutout_path, target_h):
    p = Image.open(cutout_path).convert("RGBA")
    p = p.crop(p.getchannel("A").getbbox())
    s = target_h / p.height
    p = p.resize((int(p.width * s), target_h), Image.LANCZOS)
    pad = 60
    canvas = Image.new("RGBA", (p.width + 2 * pad, p.height + 2 * pad), (0, 0, 0, 0))
    a = Image.new("L", canvas.size, 0)
    a.paste(p.getchannel("A"), (pad, pad))
    glow_a = a.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.75))
    line_a = a.filter(ImageFilter.MaxFilter(9))
    for al, col in ((glow_a, LIME), (line_a, (200, 255, 60))):
        layer = Image.new("RGBA", canvas.size, col + (0,))
        layer.putalpha(al)
        canvas.alpha_composite(layer)
    canvas.alpha_composite(p, (pad, pad))
    return canvas, pad


def make_badge():
    bw, bh, pad = 560, 120, 30
    img = Image.new("RGBA", (bw + 2 * pad, bh + 2 * pad), (0, 0, 0, 0))
    glow = Image.new("L", img.size, 0)
    ImageDraw.Draw(glow).rounded_rectangle([pad, pad, pad + bw, pad + bh], 26, fill=200)
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    gl = Image.new("RGBA", img.size, LIME + (0,))
    gl.putalpha(glow)
    img.alpha_composite(gl)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([pad, pad, pad + bw, pad + bh], 26, fill=(255, 255, 255, 255))
    f1, f2 = inter("Bold", 58), inter("Medium", 38)
    w1 = d.textlength(BADGE_NAME, font=f1)
    w2 = d.textlength(BADGE_TAG, font=f2)
    x = pad + (bw - (w1 + 34 + w2)) / 2
    d.text((x, pad + bh / 2), BADGE_NAME, font=f1, fill=(10, 10, 10), anchor="lm")
    d.line([(x + w1 + 16, pad + 30), (x + w1 + 16, pad + bh - 30)], fill=(40, 40, 40), width=3)
    d.text((x + w1 + 34, pad + bh / 2 + 3), BADGE_TAG, font=f2, fill=(20, 20, 20), anchor="lm")
    return img


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w_ in text.split():
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) > maxw and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = t
    lines.append(cur)
    return lines


def make_summary():
    cw, ch, pad = 660, 380, 30
    img = Image.new("RGBA", (cw + 2 * pad, ch + 2 * pad), (0, 0, 0, 0))
    glow = Image.new("L", img.size, 0)
    ImageDraw.Draw(glow).rounded_rectangle([pad, pad, pad + cw, pad + ch], 26, fill=170)
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    gl = Image.new("RGBA", img.size, LIME + (0,))
    gl.putalpha(glow)
    img.alpha_composite(gl)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([pad, pad, pad + cw, pad + ch], 26, fill=(150, 200, 30, 215), outline=(214, 255, 62, 255), width=3)
    d.text((pad + 34, pad + 34), "Professional Summary", font=inter("SemiBold", 42), fill=(255, 255, 255))
    bx0, by0, bx1, by1 = pad + 30, pad + 110, pad + cw - 30, pad + ch - 30
    d.rounded_rectangle([bx0, by0, bx1, by1], 14, fill=(255, 255, 255, 255))
    f = inter("Medium", 29)
    y = by0 + 26
    for line in wrap(d, SUMMARY, f, bx1 - bx0 - 48):
        d.text((bx0 + 24, y), line, font=f, fill=(25, 25, 25))
        y += 42
    return img


def star(d, cx, cy, r, col):
    k = r * 0.28
    d.polygon([(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k), (cx, cy + r),
               (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)], fill=col)


def make_skill(text, col):
    f = inter("Regular", 46)
    tw = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f))
    img = Image.new("RGBA", (tw + 110, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    star(d, 26, 35, 24, col + (255,))
    d.text((66, 35), text, font=f, fill=(255, 255, 255), anchor="lm")
    d.rectangle([66 + tw + 8, 14, 66 + tw + 14, 56], fill=col + (255,))
    return img


def make_text(text, f, col):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    b = d.textbbox((0, 0), text, font=f)
    img = Image.new("RGBA", (b[2] - b[0] + 8, b[3] - b[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((4 - b[0], 4 - b[1]), text, font=f, fill=col)
    return img


def shadow_for(size, r, blur=18, alpha=70):
    w, h = size
    pad = blur * 2
    m = Image.new("L", (w + 2 * pad, h + 2 * pad), 0)
    ImageDraw.Draw(m).rounded_rectangle([pad, pad + 8, pad + w, pad + h + 8], r, fill=alpha)
    m = m.filter(ImageFilter.GaussianBlur(blur))
    s = Image.new("RGBA", m.size, (0, 0, 0, 0))
    s.putalpha(m)
    return s, pad


# ---------------- video readers ----------------
class Clip:
    def __init__(self, path, size, start=0.0):
        self.size = size
        w, h = size
        self.p = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path, "-vf",
             f"fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.last = Image.new("RGB", size, (20, 20, 20))

    def next(self):
        n = self.size[0] * self.size[1] * 3
        buf = self.p.stdout.read(n)
        if len(buf) == n:
            self.last = Image.frombytes("RGB", self.size, buf)
        return self.last


def main():
    clips = [os.path.join(MEDIA, f"clip{i}.mp4") for i in (1, 2, 3)]
    showcase = os.path.join(MEDIA, "showcase.mp4")
    if os.path.exists(showcase):
        # one showcase edit: every tile shows a different moment of it (start seconds)
        src_b = [(showcase, 0.5), (showcase, 4.6), (showcase, 7.2)]
        src_c = [(showcase, 3.0), None, (showcase, 5.5), (showcase, 0.0)]
    else:
        src_b = [(clips[0], 2.0), (clips[1], 1.0), (clips[2], 1.0)]
        src_c = [(clips[2], 3.0), None, (clips[0], 8.0), (clips[1], 6.0)]
    bg = make_bg((W, H))
    port = make_portfolio_text()
    port_x, port_y = (W - port.width) // 2, 70
    person, ppad = make_person(os.path.join(MEDIA, "person-cutout.png"), 900)
    person_x = (W - person.width) // 2
    person_y_final = H - person.height + ppad + 40
    badge = make_badge()
    summary = make_summary()
    skills = [make_skill(t, c) for t, c in SKILLS]
    top_f = inter("Regular", 50)
    top_l, top_m, top_r = (make_text(s, top_f, (255, 255, 255)) for s in (TOP_LEFT, TOP_MID, TOP_RIGHT))
    serif_it = os.path.join(FONTS, "CormorantGaramond-Italic.ttf")
    hi = make_text("Hi I am", font(serif_it, 64, 500), LIME)
    name = make_text(NAME, font(serif_it, 92, 700), LIME)

    def scene_a(t):
        img = bg.copy()
        # PORTFOLIO wipe left -> right
        r = prog(t, 0.1, 1.5)
        if r > 0:
            cw = max(1, int(port.width * r))
            img.alpha_composite(port.crop((0, 0, cw, port.height)), (port_x, port_y))
        # top line
        a = prog(t, 1.8, 2.4)
        paste(img, top_l, 170, 28, a)
        paste(img, top_m, (W - top_m.width) // 2, 28, a)
        paste(img, top_r, W - 170 - top_r.width, 28, a)
        # person rises
        k = prog(t, 1.2, 2.2)
        if k > 0:
            paste(img, person, person_x, person_y_final + 420 * (1 - k), min(1, k * 1.5))
        # name, left (drawn over the person so the full name stays readable)
        a = prog(t, 3.5, 4.2)
        paste(img, hi, 240, 565 + 30 * (1 - a), a)
        paste(img, name, 210, 630 + 30 * (1 - a), a)
        # summary card from the left
        k = prog(t, 4.6, 5.3)
        paste(img, summary, 170 - 700 * (1 - k), 740, k)
        # badge pop
        k = prog(t, 5.6, 6.0)
        if k > 0:
            s = 0.85 + 0.15 * k
            b = badge.resize((int(badge.width * s), int(badge.height * s)), Image.BICUBIC)
            paste(img, b, 1030 + (badge.width - b.width) / 2, 250 + (badge.height - b.height) / 2, k)
        # skills, one after another
        for i, sk in enumerate(skills):
            k = prog(t, 6.3 + 0.35 * i, 6.6 + 0.35 * i)
            paste(img, sk, 1240 + 60 * (1 - k), 620 + 78 * i, k)
        # camera push-in and back out
        z = 1 + 0.38 * prog(t, 4.2, 4.9) - 0.38 * prog(t, 9.3, 9.9)
        if z > 1.001:
            cx, cy = 0.47 * W, 0.58 * H
            vw, vh = W / z, H / z
            x0 = min(max(0, cx - vw / 2), W - vw)
            y0 = min(max(0, cy - vh / 2), H - vh)
            img = img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + vw, y0 + vh))
        return img

    # scene B tiles
    tw_, th_ = 400, 700
    gap = 20
    bx0 = (W - (4 * tw_ + 3 * gap)) // 2
    by0 = 250
    tmask = rounded_mask((tw_, th_), 18)
    tshadow, tsp = shadow_for((tw_, th_), 18)
    card = make_bg((tw_, th_), (0.5, 0.35))
    pc = person.copy()
    s = (th_ * 0.85) / pc.height
    pc = pc.resize((int(pc.width * s), int(pc.height * s)), Image.LANCZOS)
    card.alpha_composite(pc, ((tw_ - pc.width) // 2, th_ - pc.height + int(ppad * s)))
    card.putalpha(tmask)
    short_title = make_text(SHORT_TITLE, inter("Regular", 46), (30, 30, 34))
    long_title = make_text(LONG_TITLE, inter("Regular", 46), (30, 30, 34))
    readers_b = None

    # scene C grid
    gw, gh, ggap = 720, 405, 30
    gx0 = (W - (2 * gw + ggap)) // 2
    gy0 = 200
    gmask = rounded_mask((gw, gh), 14)
    gshadow, gsp = shadow_for((gw, gh), 14)
    readers_c = None
    mini_frames = []

    def tile_pop(t, a0):
        k = prog(t, a0, a0 + 0.35)
        return k, 0.92 + 0.08 * k

    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    silent = OUT.replace(".mp4", "_no-audio.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                            "-pix_fmt", "yuv420p", "-movflags", "+faststart", silent], stdin=subprocess.PIPE)
    n_total = int(TOTAL * FPS)
    for n in range(n_total):
        t = n / FPS
        if t < 10.9:
            frame = scene_a(t)
            if n % 2 == 0:
                mini_frames.append(frame.convert("RGB").resize((gw, gh), Image.BILINEAR))
            # flash to white 10.6 -> 10.9
            wa = prog(t, 10.6, 10.9)
            if wa > 0:
                frame = Image.blend(frame.convert("RGB"), Image.new("RGB", (W, H), WHITE_BG), wa).convert("RGBA")
        elif t < 16.75:
            if readers_b is None:
                readers_b = [Clip(pth, (tw_, th_), st) for pth, st in src_b]
            frame = Image.new("RGBA", (W, H), WHITE_BG + (255,))
            paste(frame, short_title, (W - short_title.width) // 2, 150, prog(t, 11.0, 11.4))
            tiles = [r.next().convert("RGBA") for r in readers_b] + [card]
            for i, tile in enumerate(tiles):
                k, s = tile_pop(t, 11.3 + 0.15 * i)
                if k <= 0:
                    continue
                if tile is not card:
                    tile = tile.copy()
                    tile.putalpha(tmask)
                x = bx0 + i * (tw_ + gap)
                tt = tile.resize((int(tw_ * s), int(th_ * s)), Image.BILINEAR)
                paste(frame, tshadow, x - tsp, by0 - tsp, k)
                paste(frame, tt, x + (tw_ - tt.width) / 2, by0 + (th_ - tt.height) / 2, k)
            # fade into scene C
            fo = prog(t, 16.4, 16.75)
            if fo > 0:
                frame = Image.blend(frame.convert("RGB"), Image.new("RGB", (W, H), WHITE_BG), fo).convert("RGBA")
        else:
            if readers_c is None:
                readers_c = [Clip(sp[0], (gw, gh), sp[1]) if sp else None for sp in src_c]
            frame = Image.new("RGBA", (W, H), WHITE_BG + (255,))
            paste(frame, long_title, (W - long_title.width) // 2, 105, prog(t, 16.7, 17.1))
            for i, r in enumerate(readers_c):
                if r is None:
                    idx = int((t - 16.75) * FPS / 2) % max(1, len(mini_frames))
                    tile = mini_frames[idx].convert("RGBA")
                else:
                    tile = r.next().convert("RGBA")
                tile.putalpha(gmask)
                k, s = tile_pop(t, 16.9 + 0.15 * i)
                if k <= 0:
                    continue
                x = gx0 + (i % 2) * (gw + ggap)
                y = gy0 + (i // 2) * (gh + ggap)
                tt = tile.resize((int(gw * s), int(gh * s)), Image.BILINEAR)
                paste(frame, gshadow, x - gsp, y - gsp, k)
                paste(frame, tt, x + (gw - tt.width) / 2, y + (gh - tt.height) / 2, k)
        enc.stdin.write(frame.convert("RGB").tobytes())
        if n % 75 == 0:
            print(f"  {t:5.1f}s", flush=True)
    enc.stdin.close()
    enc.wait()
    for rs in (readers_b or []) + [r for r in (readers_c or []) if r]:
        rs.p.kill()
    print("no audio  :", silent)
    music = os.path.join(MEDIA, "music.m4a")
    if os.path.exists(music):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", music, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL), OUT], check=True)
        print("with music:", OUT)


if __name__ == "__main__":
    main()
