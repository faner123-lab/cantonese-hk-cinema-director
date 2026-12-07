#!/usr/bin/env python3
"""
60fps Sub-Pixel HK Cinema Obsidian Intertitle Card Generator.
Produces a museum-grade, warm-obsidian mid-film title card (e.g. '留分寸 · 才严谨')
with optically symmetrical champagne hairlines, subtle 35mm optical halation,
sub-pixel BICUBIC affine optical push-in (zero 1px stair-stepping), and live celluloid grain.

Replaces cheap slow-motion hacks whenever a clip needs a clean tonal breath or tail rescue.
"""
import argparse
import pathlib
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter


def find_font(candidates: list[str], fallback: pathlib.Path | None = None) -> pathlib.Path:
    search_dirs = [
        pathlib.Path(r"C:\Windows\Fonts"),
        pathlib.Path("/System/Library/Fonts"),
        pathlib.Path("/Library/Fonts"),
        pathlib.Path("/usr/share/fonts"),
    ]
    for c in candidates:
        p = pathlib.Path(c)
        if p.exists():
            return p
        for d in search_dirs:
            if d.exists():
                direct = d / c
                if direct.exists():
                    return direct
                matches = list(d.rglob(c))
                if matches:
                    return matches[0]
    if fallback and fallback.exists():
        return fallback
    raise FileNotFoundError(f"Could not locate any font from: {candidates}")


def draw_tracked_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, cx_pos: float, y_pos: float, fill, tracking: int) -> float:
    advances = [draw.textlength(ch, font=font) for ch in text]
    total_w = sum(advances) + tracking * max(0, len(text) - 1)
    x = cx_pos - total_w / 2.0
    for ch, adv in zip(text, advances):
        draw.text((x, y_pos), ch, font=font, fill=fill)
        x += adv + tracking
    return total_w


def build_intertitle(
    title: str,
    subtitle: str,
    out_mp4: pathlib.Path,
    duration: float = 1.20,
    width: int = 1280,
    height: int = 720,
    fps: int = 60,
    zoom_amount: float = 0.036,
    main_font_arg: str | None = None,
    sub_font_arg: str | None = None,
    preview_jpg: pathlib.Path | None = None,
) -> None:
    # 1.25x supersampled plate for buttery-smooth sub-pixel BICUBIC zoom
    W, H = int(width * 1.25), int(height * 1.25)
    n_frames = int(round(fps * duration))

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W * 0.5, H * 0.43
    rx, ry = W * 0.56, H * 0.62
    dist2 = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    falloff = np.exp(-1.55 * dist2)

    base_rgb = np.stack([
        5.0 + 18.0 * falloff,
        4.5 + 14.5 * falloff,
        4.0 + 11.0 * falloff,
    ], axis=-1).clip(0, 255).astype(np.uint8)
    bg = Image.fromarray(base_rgb)

    main_candidates = ([main_font_arg] if main_font_arg else []) + [
        "NotoSerifSC-VF.ttf", "NotoSerifSC-SemiBold.otf", "NotoSerifCJK-SemiBold.ttc",
        "simkai.ttf", "STSong.ttf", "simsun.ttc",
    ]
    sub_candidates = ([sub_font_arg] if sub_font_arg else []) + [
        "georgia.ttf", "Georgia.ttf", "Times.ttc", "DejaVuSerif.ttf",
    ]
    main_fp = find_font(main_candidates)
    sub_fp = find_font(sub_candidates, fallback=main_fp)

    main_size = int(round(96 * (height / 720.0)))
    sub_size = int(round(21 * (height / 720.0)))
    main_font = ImageFont.truetype(str(main_fp), main_size)
    try:
        main_font.set_variation_by_axes([600])
    except Exception:
        pass
    sub_font = ImageFont.truetype(str(sub_fp), sub_size)

    # Measure exact glyph ink bounds so top & bottom champagne hairlines are 100% optically symmetrical
    probe = Image.new("L", (W, H), 0)
    main_y = int(H * 0.355)
    tracking = int(round(19 * (height / 720.0)))
    draw_tracked_text(ImageDraw.Draw(probe), title, main_font, W / 2.0, main_y, 255, tracking=tracking)
    bbox = probe.getbbox() or (0, main_y, W, main_y + main_size)
    rule_pad = int(round(32 * (height / 720.0)))
    line_y_top = bbox[1] - rule_pad
    line_y_bot = bbox[3] + rule_pad

    # Soft 35mm optical halation bloom
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_tracked_text(ImageDraw.Draw(glow), title, main_font, W / 2.0, main_y, (242, 224, 186, 64), tracking=tracking)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=9))

    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg)
    line_w = int(round(230 * (width / 1280.0)))
    fd.line([(W / 2 - line_w / 2, line_y_top), (W / 2 + line_w / 2, line_y_top)], fill=(214, 192, 146, 92), width=2)
    draw_tracked_text(fd, title, main_font, W / 2.0, main_y, (246, 238, 220, 255), tracking=tracking)
    fd.line([(W / 2 - line_w / 2, line_y_bot), (W / 2 + line_w / 2, line_y_bot)], fill=(214, 192, 146, 92), width=2)

    if subtitle.strip():
        sub_track = int(round(9 * (height / 720.0)))
        draw_tracked_text(fd, subtitle.strip(), sub_font, W / 2.0, line_y_bot + int(round(26 * (height / 720.0))), (186, 170, 138, 195), tracking=sub_track)

    plate = Image.alpha_composite(bg.convert("RGBA"), glow)
    plate = Image.alpha_composite(plate, fg).convert("RGB")

    if preview_jpg:
        preview_jpg.parent.mkdir(parents=True, exist_ok=True)
        plate.resize((width, height), Image.Resampling.LANCZOS).save(preview_jpg, quality=95)

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", str(fps), "-i", "-",
            "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ],
        stdin=subprocess.PIPE,
    )

    rng = np.random.default_rng(2026)
    live_grain = np.zeros((height, width, 1), dtype=np.float32)
    for idx in range(n_frames):
        p = idx / max(1, n_frames - 1)
        zoom = 1.0 + zoom_amount * (1.0 - (1.0 - p) ** 1.35)
        sx = (W / width) / zoom
        sy = (H / height) / zoom
        ox = W * 0.50 - (width * 0.50) * sx
        oy = H * 0.44 - (height * 0.44) * sy
        frame = plate.transform(
            (width, height),
            Image.Transform.AFFINE,
            (sx, 0.0, ox, 0.0, sy, oy),
            resample=Image.Resampling.BICUBIC,
        )
        arr = np.asarray(frame, dtype=np.float32)
        if idx % 2 == 0:
            live_grain = rng.normal(0.0, 1.85, size=(height, width, 1)).astype(np.float32)
        ff.stdin.write(np.clip(arr + live_grain, 0, 255).astype(np.uint8).tobytes())

    ff.stdin.close()
    ret = ff.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg exited with status {ret}")
    print(f"Rendered {n_frames}-frame 60fps HK intertitle -> {out_mp4}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a 60fps HK Cinema obsidian intertitle card MP4.")
    parser.add_argument("--title", required=True, help="Main Chinese title (e.g. '留分寸 · 才严谨')")
    parser.add_argument("--subtitle", default="", help="Optional small tracked English epigraph")
    parser.add_argument("--duration", type=float, default=1.20, help="Clip duration in seconds (default 1.20)")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--fps", type=int, default=60)
    parser.add_argument("--out", type=pathlib.Path, required=True, help="Output MP4 path")
    parser.add_argument("--preview", type=pathlib.Path, default=None, help="Optional preview JPG path")
    parser.add_argument("--main-font", default=None, help="Optional custom font path for title")
    parser.add_argument("--sub-font", default=None, help="Optional custom font path for subtitle")
    args = parser.parse_args()

    build_intertitle(
        title=args.title,
        subtitle=args.subtitle,
        out_mp4=args.out,
        duration=args.duration,
        width=args.width,
        height=args.height,
        fps=args.fps,
        main_font_arg=args.main_font,
        sub_font_arg=args.sub_font,
        preview_jpg=args.preview,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
