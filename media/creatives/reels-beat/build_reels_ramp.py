"""Wykes speed-ramp reels: cuts start fast and slow down, every shot opens with a fast push that eases
into a slow drift, and shots change with whip-pan or zoom-blur transitions. Brand kept: logo plate on
every frame, stone label pill, forest quotations bar + headline on the end shot. No audio (trending
sound goes on in the app). Usage: python3 build_reels_ramp.py [name ...] [--stills]
"""
import math, os, subprocess, sys
from PIL import Image, ImageEnhance
sys.path.insert(0, os.path.dirname(__file__))
from build_reels_beat import W, H, FPS, BASE, OUT, logo_plate, pill, contact_bar, headline, cover_fit, ease

VID = '/home/claude/wk/job_patio/vid1080.mp4'


def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def center_zoom(img, s):
    if abs(s - 1) < 1e-3:
        return img
    cw, ch = W / s, H / s
    return img.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))


def hblur(img, px):
    if px < 2:
        return img
    k = 1 + px / 6
    return img.resize((max(8, int(W / k)), H), Image.BILINEAR).resize((W, H), Image.BILINEAR)


def zblur(img, s, spread):
    """Zoom blur: average of three centre zooms."""
    a = center_zoom(img, s)
    if spread < 0.01:
        return a
    b = center_zoom(img, s * (1 + spread))
    c = center_zoom(img, s * (1 + 2 * spread))
    return Image.blend(Image.blend(a, b, 0.5), c, 0.33)


class Photo:
    """Still with a speed ramp: a fast push-in over the first ~0.25 s that settles into a slow drift."""
    def __init__(self, path, label=None, focus=(0.5, 0.5), push=(1.0, 0.10, 0.04), seed=0):
        src = Image.open(BASE + path).convert('RGB')
        self.extra = push[1] + push[2] + 0.08
        self.big, _ = cover_fit(src, 1.0 + self.extra)
        self.label, self.focus, self.push, self.seed = label, focus, push, seed

    def frame(self, t, dur):
        fast = self.push[1] * (1 - math.exp(-t / 0.09))          # quick punch-in
        slow = self.push[2] * smooth(t / max(dur, 0.3))             # slow creep after it
        sc = self.push[0] + fast + slow
        k = sc / (1.0 + self.extra)
        bw, bh = self.big.width, self.big.height
        cw, ch = W / k, H / k
        ph = self.seed * 1.7
        dx = 10 * math.sin(2 * math.pi * 0.8 * t + ph) + 4 * math.sin(2 * math.pi * 2.1 * t + ph * 2)
        dy = 7 * math.sin(2 * math.pi * 0.6 * t + ph + 1) + 3 * math.sin(2 * math.pi * 1.7 * t + ph)
        cx = min(max(self.focus[0] * bw + dx / k, cw / 2), bw - cw / 2)
        cy = min(max(self.focus[1] * bh + dy / k, ch / 2), bh - ch / 2)
        return self.big.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))


class Clip:
    """Real footage with a speed ramp: plays ~3x at the start and slows to ~0.6x by the end."""
    def __init__(self, path, start, src_len, label=None):
        self.label, self.src_len = label, src_len
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-t', str(src_len + 0.2), '-i', path,
                              '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        n = len(raw) // (W * H * 3)
        self.frames = [Image.frombytes('RGB', (W, H), raw[i * W * H * 3:(i + 1) * W * H * 3]) for i in range(n)]

    def frame(self, t, dur):
        u = min(max(t / dur, 0), 1)
        st = self.src_len * (0.8 * (1 - (1 - u) ** 2) + 0.2 * u)
        return self.frames[min(int(st * FPS), len(self.frames) - 1)]


def build(name, shots, durs, end_text, trans=('whip_l', 'zoom', 'whip_r', 'zoom'), stills=False):
    assert len(shots) == len(durs)
    starts, t = [], 0.0
    for d in durs:
        starts.append(t); t += d
    total = t
    plate, bar, head = logo_plate(), contact_bar(), headline(end_text)
    pills = {s.label: pill(s.label) for s in shots if s.label}
    end_at = starts[-1] + 0.3

    def shot_frame(i, gt):
        return shots[i].frame(max(gt - starts[i], 0.0), durs[i])

    proc = None
    tmp = f'{OUT}/{name}.part.mp4'
    if not stills:
        proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                                 '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                                 '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    nfr = int(round(total * FPS))
    snaps = []
    for f in range(nfr):
        gt = f / FPS
        i = max(k for k in range(len(starts)) if starts[k] <= gt + 1e-9)
        img = None
        # transition window around each cut: half before, half after; shorter when shots are short
        for c in range(1, len(starts)):
            T = min(0.28, 0.45 * min(durs[c - 1], durs[c]))
            a, b = starts[c] - T / 2, starts[c] + T / 2
            if a <= gt < b:
                p = (gt - a) / T
                A, B = shot_frame(c - 1, gt), shot_frame(c, gt)
                kind = trans[(c - 1) % len(trans)]
                if kind.startswith('whip'):
                    d = -1 if kind == 'whip_l' else 1
                    e = smooth(p)
                    off = int(e * W)
                    canvas = Image.new('RGB', (W, H))
                    canvas.paste(A, (d * off, 0))
                    canvas.paste(B, (d * off - d * W, 0))
                    img = hblur(canvas, 140 * math.sin(math.pi * p))
                else:
                    if p < 0.5:
                        q = p / 0.5
                        img = zblur(A, 1 + 0.45 * q * q, 0.05 * q)
                        img = ImageEnhance.Brightness(img).enhance(1 + 0.35 * q)
                    else:
                        q = (1 - p) / 0.5
                        img = zblur(B, 1 + 0.35 * q * q, 0.05 * q)
                        img = ImageEnhance.Brightness(img).enhance(1 + 0.35 * q)
                break
        if img is None:
            img = shot_frame(i, gt)
        fr = img.convert('RGBA')
        fr.alpha_composite(plate)
        lab = shots[i].label
        if lab:
            T = min(0.28, 0.45 * min(durs[i - 1], durs[i])) if i else 0
            since = gt - (starts[i] + T / 2)
            if since >= 0:
                pl = pills[lab]
                if since < 0.1 and i:
                    pl = pl.copy(); pl.putalpha(pl.getchannel('A').point(lambda v, a=since / 0.1: int(v * a)))
                fr.alpha_composite(pl)
        if gt >= end_at:
            u = ease((gt - end_at) / 0.35)
            off = int((1 - u) * 260)
            hl = head.copy(); hl.putalpha(hl.getchannel('A').point(lambda v: int(v * u)))
            fr.alpha_composite(hl, (0, off // 2))
            bl = bar.copy(); bl.putalpha(bl.getchannel('A').point(lambda v: int(v * u)))
            fr.alpha_composite(bl, (0, off))
        rgb = fr.convert('RGB')
        if stills and (f % 3 == 0 or f == nfr - 1):
            snaps.append(rgb.resize((216, 384)))
            last = rgb
        if proc:
            proc.stdin.write(rgb.tobytes())
    if proc:
        proc.stdin.close(); proc.wait()
        if proc.returncode == 0:
            os.replace(tmp, f'{OUT}/{name}.mp4')
    if stills:
        tw, th, cols = 216, 384, 10
        sheet = Image.new('RGB', (tw * cols, th * math.ceil(len(snaps) / cols)), 'white')
        for k, im in enumerate(snaps):
            sheet.paste(im, ((k % cols) * tw, (k // cols) * th))
        sheet.save(f'{OUT}/{name}_stills.jpg', quality=70)
        last.save(f'{OUT}/{name}_cover.jpg', quality=90)
    print(name, f'{total:.2f}s', nfr, 'frames')


RAMP9 = [0.38, 0.38, 0.42, 0.48, 0.56, 0.66, 0.8, 0.95, 1.15]   # fast to slow


def r_lineup():
    s = [Photo('sets/S1_teak-job_3.jpg', 'Teak, gate to match', (0.5, 0.55), seed=1),
         Photo('sets/S5_black_2.jpg', 'Black on black', seed=2),
         Photo('sets/S2_charcoal-run_1.jpg', 'Charcoal', (0.6, 0.55), seed=3),
         Photo('sets/S6_grey-black-posts_1.jpg', 'Grey on black posts', seed=4),
         Photo('sets/S7_grey-concrete-posts_3.jpg', 'Grey on concrete posts', seed=5),
         Photo('sets/S1_teak-job_4.jpg', 'Teak', seed=6),
         Photo('sets/S8_patio_2.jpg', 'Grey round a patio', (0.5, 0.45), seed=7),
         Photo('sets/S3_50mm-closeups_1.jpg', '50mm boards', (0.45, 0.5), seed=8),
         Photo('clive3/P08_six-colours.jpg', 'Six colours', seed=9),
         Photo('sets/S6_grey-black-posts_5.jpg', None, push=(1.0, 0.06, 0.06), seed=10)]
    return s, RAMP9 + [2.6], 'FITTED ANYWHERE IN IRELAND'


def r_detail():
    s = [Photo('sets/S3_50mm-closeups_1.jpg', None, (0.35, 0.5), push=(1.12, 0.14, 0.06), seed=1),
         Photo('clive3/P03_black-post-closeup.jpg', None, (0.4, 0.4), push=(1.08, 0.12, 0.06), seed=2),
         Photo('sets/S3_50mm-closeups_2.jpg', None, (0.4, 0.5), push=(1.10, 0.12, 0.06), seed=3),
         Clip(VID, 0.0, 2.0),
         Photo('sets/S6_grey-black-posts_2.jpg', seed=4),
         Photo('clive3/P05_grey-black-posts-wet.jpg', seed=5),
         Photo('sets/S7_grey-concrete-posts_3.jpg', seed=6),
         Clip(VID, 2.2, 2.0),
         Photo('clive3/P02_black-run.jpg', None, push=(1.0, 0.06, 0.06), seed=7)]
    return s, [0.45, 0.45, 0.55, 1.1, 0.6, 0.7, 0.85, 1.3, 2.8], "NO PAINTING. WON'T ROT."


def r_black():
    lab = 'Black on black'
    s = [Photo('clive3/P03_black-post-closeup.jpg', lab, (0.4, 0.4), push=(1.06, 0.12, 0.05), seed=1),
         Photo('sets/S5_black_3.jpg', lab, seed=2),
         Photo('sets/S5_black_1.jpg', lab, (0.55, 0.5), seed=3),
         Photo('clive3/P02_black-run.jpg', lab, seed=4),
         Photo('sets/S5_black_4.jpg', lab, seed=5),
         Photo('sets/S5_black_2.jpg', lab, seed=6),
         Photo('clive3/P01_black-patio.jpg', None, push=(1.0, 0.06, 0.06), seed=7)]
    return s, [0.4, 0.45, 0.55, 0.7, 0.9, 1.15, 2.8], 'BOLTED DOWN ON STEEL PLATES'


def r_greyblack():
    lab = 'Grey on black posts'
    s = [Photo('sets/S6_grey-black-posts_3.jpg', lab, (0.5, 0.5), seed=1),
         Photo('clive3/P05_grey-black-posts-wet.jpg', lab, seed=2),
         Photo('sets/S6_grey-black-posts_2.jpg', lab, seed=3),
         Photo('sets/S6_grey-black-posts_4.jpg', lab, (0.4, 0.5), seed=4),
         Photo('clive3/P04_grey-black-posts-gravel.jpg', lab, seed=5),
         Photo('sets/S6_grey-black-posts_1.jpg', lab, seed=6),
         Photo('sets/S6_grey-black-posts_5.jpg', None, push=(1.0, 0.06, 0.06), seed=7)]
    return s, [0.4, 0.45, 0.55, 0.7, 0.9, 1.15, 2.8], 'NOTHING TO PAINT OR STAIN'


def r_teak():
    lab = 'Teak, gate to match'
    s = [Photo('sets/S1_teak-job_4.jpg', lab, (0.5, 0.45), push=(1.06, 0.12, 0.05), seed=1),
         Photo('sets/S1_teak-job_2.jpg', lab, (0.35, 0.5), seed=2),
         Photo('sets/S4_teak-and-charcoal_3.jpg', lab, seed=3),
         Photo('sets/S1_teak-job_3.jpg', lab, seed=4),
         Photo('sets/S1_teak-job_1.jpg', None, (0.3, 0.6), push=(1.0, 0.06, 0.06), seed=5)]
    return s, [0.45, 0.6, 0.85, 1.15, 2.9], 'TEAK WITH A GATE TO MATCH'


def r_concrete():
    s = [Photo('sets/S2_charcoal-run_3.jpg', 'Charcoal', seed=1),
         Photo('sets/S2_charcoal-run_1.jpg', 'Charcoal', (0.6, 0.55), seed=2),
         Photo('sets/S2_charcoal-run_2.jpg', 'Charcoal', seed=3),
         Photo('clive3/P06_grey-concrete-corner.jpg', 'Grey', seed=4),
         Photo('sets/S7_grey-concrete-posts_1.jpg', 'Grey', (0.4, 0.5), seed=5),
         Photo('clive3/P07_grey-concrete-paving.jpg', 'Grey', seed=6),
         Photo('sets/S7_grey-concrete-posts_2.jpg', 'Grey', (0.6, 0.5), seed=7),
         Photo('clive3/P09_grey-concrete-paving-2.jpg', None, push=(1.0, 0.06, 0.06), seed=8)]
    return s, [0.4, 0.42, 0.48, 0.58, 0.7, 0.85, 1.1, 2.8], 'ON CONCRETE POSTS'


def r_athlone():
    lab = 'Athlone'
    s = [Clip(VID, 0.0, 1.6, lab),
         Photo('sets/S8_patio_3.jpg', lab, seed=1),
         Photo('sets/S8_patio_4.jpg', lab, seed=2),
         Clip(VID, 2.0, 2.2, lab),
         Photo('sets/S8_patio_2.jpg', lab, seed=3),
         Clip(VID, 11.0, 2.4, lab),
         Photo('sets/S8_patio_1.jpg', None, push=(1.0, 0.06, 0.06), seed=4)]
    return s, [0.5, 0.45, 0.55, 1.0, 0.85, 1.2, 2.8], 'FENCE AND PATIO IN ONE JOB'


REELS = {'A2_lineup-ramp': r_lineup, 'B2_detail-ramp': r_detail, 'C_black-on-black': r_black,
         'D_grey-black-posts': r_greyblack, 'E_teak-gate': r_teak, 'F_concrete-posts': r_concrete,
         'G_athlone-patio': r_athlone}

if __name__ == '__main__':
    stills = '--stills' in sys.argv
    names = [a for a in sys.argv[1:] if not a.startswith('--')] or list(REELS)
    for n in names:
        s, d, txt = REELS[n]()
        build('wykes-' + n, s, d, txt, stills=stills)
