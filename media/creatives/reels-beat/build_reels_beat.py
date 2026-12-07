"""Wykes beat-cut reels in the style of the two reference reels (handheld lineup + close-up to reveal).
Brand kept: forest logo plate top-right on every frame, stone label pill, forest quotations bar at the end.
No audio on purpose: a trending sound is added in the Facebook/Instagram app. Cuts sit on a 0.5 s grid
(120 BPM), so most trending tracks land on the cuts.
Usage: python3 build_reels_beat.py [A|B|all] [--stills]
"""
import math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BASE = '/home/claude/wykes-leads-repo/media/creatives/'
FT = '/home/claude/blotato/contentskills/library/themes/wykes/fonts/files/'
LOGO = '/home/claude/wk/src/logo/wykes-logo-white.png'
OUT = '/home/claude/wk/reelx/out'
os.makedirs(OUT, exist_ok=True)
FOREST, GREEN, LEAF, STONE = (30, 42, 32), (59, 122, 74), (72, 147, 89), (244, 242, 236)


def tight(size, wght):
    f = ImageFont.truetype(FT + 'InterTight-Variable.ttf', size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def mont(size, wght):
    f = ImageFont.truetype(FT + 'Montserrat-Variable.ttf', size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


SERIF_I = ImageFont.truetype(FT + 'InstrumentSerif-Italic.ttf', 40)


def shadow_layer(size, draw_fn, blur=18, alpha=110):
    """Soft drop shadow for a shape drawn by draw_fn(ImageDraw, fill)."""
    sh = Image.new('RGBA', size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(sh), (0, 0, 0, alpha))
    return sh.filter(ImageFilter.GaussianBlur(blur))


def logo_plate():
    """Forest plate with the white logo and a thin leaf rule, right edge x=1020, top y=322."""
    w = 330; lw = w - 56; lh = round(lw * 160 / 605); h = lh + 44
    x, y = 1020 - w, 322
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lay.alpha_composite(shadow_layer((W, H), lambda d, f: d.rounded_rectangle([x, y + 8, x + w, y + h + 8], 22, fill=f)))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x, y, x + w, y + h], 22, fill=FOREST + (240,))
    d.rounded_rectangle([x + 28, y + h - 10, x + w - 28, y + h - 6], 2, fill=LEAF + (255,))
    logo = Image.open(LOGO).convert('RGBA').resize((lw, lh), Image.LANCZOS)
    lay.alpha_composite(logo, (x + 28, y + 18))
    return lay


def pill(text):
    """Stone pill with a green map-pin dot, left x=60, vertically centred on the logo plate."""
    f = tight(46, 800)
    tw = f.getlength(text)
    h = 96; y = 322 + 2; x = 60; w = int(tw + 64 + 58)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lay.alpha_composite(shadow_layer((W, H), lambda d, fl: d.rounded_rectangle([x, y + 8, x + w, y + h + 8], h // 2, fill=fl)))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x, y, x + w, y + h], h // 2, fill=STONE + (246,))
    cx, cy = x + 46, y + h // 2 - 4
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=GREEN + (255,))
    d.polygon([(cx - 12, cy + 7), (cx + 12, cy + 7), (cx, cy + 30)], fill=GREEN + (255,))
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=STONE + (255,))
    d.text((x + 82, y + h // 2), text, font=f, fill=FOREST + (255,), anchor='lm')
    return lay


def contact_bar(y=1290):
    """Forest quotations bar like the brand stories (green edge stripe, dot, caps label, big number)."""
    x, w, h = 60, 960, 196
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lay.alpha_composite(shadow_layer((W, H), lambda d, f: d.rounded_rectangle([x, y + 10, x + w, y + h + 10], 30, fill=f), 22, 130))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x, y, x + w, y + h], 30, fill=FOREST + (245,))
    d.rounded_rectangle([x, y, x + 16, y + h], 8, fill=GREEN + (255,))
    d.rectangle([x + 8, y, x + 16, y + h], fill=GREEN + (255,))
    d.ellipse([x + 52, y + 84, x + 100, y + 132], fill=LEAF + (255,))
    lab = mont(30, 700)
    lx = x + 136
    for ch in 'FOR QUOTATIONS CONTACT':
        d.text((lx, y + 30), ch, font=lab, fill=(255, 255, 255, 235))
        lx += lab.getlength(ch) + 3.5
    d.text((x + w - 40, y + 30), 'on WhatsApp', font=SERIF_I, fill=LEAF + (255,), anchor='ra')
    d.text((x + 132, y + 72), '085 157 8500', font=tight(104, 900), fill=(255, 255, 255, 255))
    return lay


def headline(text, y=1150):
    """White heavy caps line with a soft shadow, centred, above the contact bar."""
    size = 74
    f = tight(size, 900)
    while f.getlength(text) > 940 and size > 40:
        size -= 2; f = tight(size, 900)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((W // 2, y + 4), text, font=f, fill=(0, 0, 0, 170), anchor='mm')
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(lay).text((W // 2, y), text, font=f, fill=(255, 255, 255, 255), anchor='mm')
    return lay


def cover_fit(img, scale):
    """Resize so the image covers W x H at the given extra scale."""
    s = max(W / img.width, H / img.height) * scale
    return img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS), s


class Photo:
    """A still made to feel handheld: slow push-in, small drift, a short punch on the cut."""
    def __init__(self, path, dur, label=None, focus=(0.5, 0.5), push=(1.06, 1.13), seed=0, punch=True):
        src = Image.open(BASE + path).convert('RGB')
        self.big, self.s = cover_fit(src, push[1] + 0.06)
        self.push, self.dur, self.label, self.focus, self.seed, self.punch = push, dur, label, focus, seed, punch

    def frame(self, t):
        u = t / self.dur
        sc = self.push[0] + (self.push[1] - self.push[0]) * (u * u * (3 - 2 * u))
        if self.punch:
            sc += 0.045 * math.exp(-t * 14)
        tot = self.push[1] + 0.06
        k = sc / tot
        bw, bh = self.big.width, self.big.height
        cw, ch = W / k, H / k
        ph = self.seed * 1.7
        dx = 14 * math.sin(2 * math.pi * 0.9 * t + ph) + 6 * math.sin(2 * math.pi * 2.3 * t + ph * 2)
        dy = 10 * math.sin(2 * math.pi * 0.7 * t + ph + 1) + 5 * math.sin(2 * math.pi * 1.9 * t + ph)
        cx = self.focus[0] * bw + dx / k
        cy = self.focus[1] * bh + dy / k
        cx = min(max(cx, cw / 2), bw - cw / 2)
        cy = min(max(cy, ch / 2), bh - ch / 2)
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        return self.big.resize((W, H), Image.BILINEAR, box=box)


class Clip:
    """A stretch of real footage, read once into memory at 1080x1920."""
    def __init__(self, path, start, dur, label=None):
        self.dur, self.label = dur, label
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-t', str(dur + 0.2), '-i', path,
                              '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        n = len(raw) // (W * H * 3)
        self.frames = [Image.frombytes('RGB', (W, H), raw[i * W * H * 3:(i + 1) * W * H * 3]) for i in range(n)]

    def frame(self, t):
        return self.frames[min(int(round(t * FPS)), len(self.frames) - 1)]


def ease(u):
    u = min(max(u, 0), 1)
    return 1 - (1 - u) ** 3


def render(name, shots, end_text=None, end_bar_at=None, stills=False):
    """Render every shot into one H.264 file (single ffmpeg pipe), overlays drawn per frame."""
    plate = logo_plate()
    bar = contact_bar()
    head = headline(end_text) if end_text else None
    pills = {s.label: pill(s.label) for s in shots if s.label}
    total = sum(s.dur for s in shots)
    tmp = f'{OUT}/{name}.part.mp4'
    proc = None
    if not stills:
        proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                                 '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                                 '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    g = 0
    t0 = 0.0
    snaps = []
    for si, s in enumerate(shots):
        n = int(round(s.dur * FPS))
        for i in range(n):
            t = i / FPS
            gt = t0 + t
            fr = s.frame(t).convert('RGBA')
            fr.alpha_composite(plate)
            if s.label:
                fr.alpha_composite(pills[s.label])
            if end_bar_at is not None and gt >= end_bar_at:
                u = ease((gt - end_bar_at) / 0.35)
                off = int((1 - u) * 260)
                if head is not None:
                    hl = head.copy(); hl.putalpha(hl.getchannel('A').point(lambda a: int(a * u)))
                    fr.alpha_composite(hl, (0, off // 2))
                bl = bar.copy(); bl.putalpha(bl.getchannel('A').point(lambda a: int(a * u)))
                fr.alpha_composite(bl, (0, off))
            rgb = fr.convert('RGB')
            if stills and i == n // 2:
                snaps.append(rgb)
            if proc:
                proc.stdin.write(rgb.tobytes())
            g += 1
        if stills and si == len(shots) - 1:
            snaps.append(rgb)
        t0 += s.dur
    if proc:
        proc.stdin.close(); proc.wait()
        if proc.returncode == 0:
            os.replace(tmp, f'{OUT}/{name}.mp4')
    if stills:
        tw = 270; th = 480
        sheet = Image.new('RGB', (tw * min(len(snaps), 6), th * math.ceil(len(snaps) / 6)), 'white')
        for k, im in enumerate(snaps):
            sheet.paste(im.resize((tw, th)), ((k % 6) * tw, (k // 6) * th))
        sheet.save(f'{OUT}/{name}_stills.jpg', quality=85)
        snaps[-1].save(f'{OUT}/{name}_end.jpg', quality=90)
    print(name, f'{total:.1f}s', g, 'frames')


def reel_a():
    # Lineup: a different finished fence on every beat, same handheld framing, like the hoodie line-up.
    d = 0.8
    shots = [
        Photo('sets/S1_teak-job_3.jpg', d, 'Teak, gate to match', (0.5, 0.55), seed=1),
        Photo('sets/S5_black_2.jpg', d, 'Black on black', (0.5, 0.5), seed=2),
        Photo('sets/S2_charcoal-run_1.jpg', d, 'Charcoal', (0.6, 0.55), seed=3),
        Photo('sets/S6_grey-black-posts_1.jpg', d, 'Grey on black posts', (0.5, 0.5), seed=4),
        Photo('sets/S7_grey-concrete-posts_3.jpg', d, 'Grey on concrete posts', (0.5, 0.5), seed=5),
        Photo('sets/S1_teak-job_4.jpg', d, 'Teak', (0.5, 0.5), seed=6),
        Photo('sets/S8_patio_2.jpg', d, 'Grey round a patio', (0.5, 0.45), seed=7),
        Photo('sets/S3_50mm-closeups_1.jpg', d, '50mm boards', (0.45, 0.5), seed=8),
        Photo('clive3/P08_six-colours.jpg', d, 'Six colours', (0.5, 0.5), seed=9),
        Photo('sets/S6_grey-black-posts_5.jpg', 2.4, None, (0.5, 0.5), push=(1.06, 1.14), seed=10),
    ]
    return shots, 'FITTED ANYWHERE IN IRELAND', 8.0 + 0.1


def reel_b():
    # Close-up to reveal: walk in, tight detail shots, then the finished garden held on screen.
    vid = '/home/claude/wk/job_patio/vid1080.mp4'
    shots = [
        Photo('sets/S3_50mm-closeups_1.jpg', 1.0, None, (0.35, 0.5), push=(1.15, 1.35), seed=1),
        Photo('clive3/P03_black-post-closeup.jpg', 1.0, None, (0.4, 0.4), push=(1.10, 1.30), seed=2),
        Photo('sets/S3_50mm-closeups_2.jpg', 1.0, None, (0.4, 0.5), push=(1.12, 1.32), seed=3),
        Clip(vid, 0.0, 1.5),
        Photo('sets/S6_grey-black-posts_2.jpg', 1.0, None, (0.5, 0.5), seed=4),
        Photo('clive3/P05_grey-black-posts-wet.jpg', 1.0, None, (0.5, 0.5), seed=5),
        Photo('sets/S7_grey-concrete-posts_3.jpg', 1.0, None, (0.5, 0.5), seed=6),
        Clip(vid, 1.6, 1.5),
        Photo('clive3/P02_black-run.jpg', 3.0, None, (0.5, 0.5), push=(1.04, 1.12), seed=7),
    ]
    return shots, "NO PAINTING. WON'T ROT.", 9.0 + 0.6


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    stills = '--stills' in sys.argv
    if which in ('A', 'all'):
        s, txt, at = reel_a(); render('wykes-beat-A_lineup', s, txt, at, stills)
    if which in ('B', 'all'):
        s, txt, at = reel_b(); render('wykes-beat-B_detail-reveal', s, txt, at, stills)
