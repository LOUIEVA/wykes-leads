import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
R = "/home/claude/wykes-leads-repo/media/creatives/reels"
OUT = "/home/claude/wk/edit2"
BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
SEMI = "/usr/share/fonts/truetype/google-fonts/Poppins-SemiBold.ttf"
if not os.path.exists(SEMI):
    SEMI = BOLD
LOGO = "/home/claude/wk/src/logo/wykes-logo-white.png"
GREEN = (46, 125, 50)


def text_box(lines, size, path, pad=34, radius=28, alpha=170, y=300):
    """Rounded dark box with white bold lines, centred, on a transparent canvas."""
    f = ImageFont.truetype(BOLD, size)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    widths = [d.textbbox((0, 0), l, font=f)[2] for l in lines]
    lh = int(size * 1.22)
    bw = max(widths) + pad * 2
    bh = lh * len(lines) + pad * 2 - int(size * 0.2)
    x0 = (W - bw) // 2
    d.rounded_rectangle([x0, y, x0 + bw, y + bh], radius, fill=(20, 22, 24, alpha))
    for i, l in enumerate(lines):
        tw = widths[i]
        d.text(((W - tw) // 2, y + pad - int(size * 0.12) + i * lh), l, font=f, fill="white")
    im.save(path)


def tick(line, path, y):
    f = ImageFont.truetype(BOLD, 52)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tw = d.textbbox((0, 0), line, font=f)[2]
    c = 64
    bw = c + 24 + tw + 60
    x0 = (W - bw) // 2
    d.rounded_rectangle([x0, y, x0 + bw, y + 100], 50, fill=(255, 255, 255, 235))
    cx, cy = x0 + 18 + c // 2, y + 50
    d.ellipse([cx - c // 2, cy - c // 2, cx + c // 2, cy + c // 2], fill=GREEN)
    d.line([(cx - 15, cy + 1), (cx - 4, cy + 13), (cx + 17, cy - 12)], fill="white", width=8, joint="curve")
    d.text((x0 + 18 + c + 22, y + 18), line, font=f, fill=(25, 25, 25))
    im.save(path)


def end_card(path, top_line):
    im = Image.new("RGBA", (W, H), (12, 14, 16, 205))
    d = ImageDraw.Draw(im)
    logo = Image.open(LOGO).convert("RGBA")
    lw = 640
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.alpha_composite(logo, ((W - lw) // 2, 520))
    f1 = ImageFont.truetype(SEMI, 50)
    f2 = ImageFont.truetype(BOLD, 64)
    f3 = ImageFont.truetype(BOLD, 112)
    def ctr(t, f, y, fill="white"):
        tw = d.textbbox((0, 0), t, font=f)[2]
        d.text(((W - tw) // 2, y), t, font=f, fill=fill)
    ctr(top_line, f1, 790)
    ctr("For quotations contact", f2, 960)
    # phone number on a green pill
    t = "085 157 8500"
    tw = d.textbbox((0, 0), t, font=f3)[2]
    d.rounded_rectangle([(W - tw) // 2 - 50, 1070, (W + tw) // 2 + 50, 1230], 80, fill=GREEN + (255,))
    ctr(t, f3, 1078)
    ctr("Anywhere in Ireland", f1, 1290, fill=(225, 225, 225))
    im.save(path)


def build(src, name, hook, ticks, endline):
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]).decode())
    p = f"{OUT}/{name}"
    text_box(hook, 74, p + "_hook.png", y=330)
    ys = [1180, 1305, 1430]
    for i, t in enumerate(ticks):
        tick(t, p + f"_t{i}.png", ys[i])
    end_card(p + "_end.png", endline)
    end_st = dur - 3.6
    t_start = [4.2, 5.4, 6.6]
    inputs = ["-i", src]
    imgs = [p + "_hook.png"] + [p + f"_t{i}.png" for i in range(3)] + [p + "_end.png"]
    for im in imgs:
        inputs += ["-loop", "1", "-t", f"{dur:.2f}", "-i", im]
    fc = [f"[0:v]scale={W}:{H}:flags=lanczos,setsar=1,unsharp=5:5:0.6,eq=contrast=1.05:saturation=1.08,format=yuv420p[v0]"]
    # hook 0.2 -> 3.9
    fc.append("[1:v]format=rgba,fade=in:st=0.2:d=0.35:alpha=1,fade=out:st=3.6:d=0.3:alpha=1[h]")
    fc.append("[v0][h]overlay=0:0:enable='between(t,0,3.95)'[v1]")
    last = "v1"
    for i in range(3):
        fc.append(f"[{i+2}:v]format=rgba,fade=in:st={t_start[i]}:d=0.3:alpha=1,fade=out:st={end_st-0.35:.2f}:d=0.3:alpha=1[k{i}]")
        fc.append(f"[{last}][k{i}]overlay=0:0:enable='between(t,{t_start[i]},{end_st:.2f})'[w{i}]")
        last = f"w{i}"
    fc.append(f"[5:v]format=rgba,fade=in:st={end_st:.2f}:d=0.4:alpha=1[e]")
    fc.append(f"[{last}][e]overlay=0:0:enable='gte(t,{end_st:.2f})',format=yuv420p[vout]")
    tmp = p + ".tmp.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-f", "lavfi", "-t", f"{dur:.2f}", "-i", "anullsrc=r=44100:cl=stereo",
           "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "6:a", "-r", "30",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
           "-t", f"{dur:.2f}", "-movflags", "+faststart", tmp]
    subprocess.run(cmd, check=True)
    os.replace(tmp, p + ".mp4")
    print(p + ".mp4", dur)


if __name__ == "__main__":
    build(f"{R}/V10_grey-black-posts-walk.mp4", "V10e_grey-black-posts",
          ["Grey composite fencing", "with black posts"],
          ["No painting or staining", "Won't rot", "Old fence taken away"],
          "Composite fencing, supplied and fitted")
    build(f"{R}/V11_grey-concrete-gate-walk.mp4", "V11e_grey-concrete-posts",
          ["Grey composite fencing", "on concrete posts"],
          ["No painting or staining", "Won't rot", "Old fence taken away"],
          "Composite fencing, supplied and fitted")
