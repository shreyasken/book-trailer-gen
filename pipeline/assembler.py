"""
assembler.py
Assembles scene images + audio into an MP4 using MoviePy.
Uses Pillow for text rendering (no ImageMagick dependency required).
"""
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


# ── Font helpers ────────────────────────────────────────────────────────────

def _load_font(size: int) -> ImageFont.FreeTypeFont:
    """Try common system font paths; fall back to PIL default."""
    candidates = [
        "/System/Library/Fonts/Helvetica.ttc",          # macOS
        "/System/Library/Fonts/SFNS.ttf",               # macOS (SF)
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",  # Linux
        "C:/Windows/Fonts/arial.ttf",                   # Windows
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


# ── Image processing ────────────────────────────────────────────────────────

def _add_caption(image_path: str, caption: str) -> str:
    """Burn a caption into the bottom of the image. Returns path to new image."""
    img = Image.open(image_path).convert("RGBA")
    w, h = img.size

    # Semi-transparent bar at the bottom
    bar_h = 100
    bar = Image.new("RGBA", (w, bar_h), (0, 0, 0, 170))
    img.paste(bar, (0, h - bar_h), bar)

    img_rgb = img.convert("RGB")
    draw = ImageDraw.Draw(img_rgb)
    font = _load_font(38)

    # Centre the text within the bar
    bbox = draw.textbbox((0, 0), caption, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (w - text_w) // 2
    y = h - bar_h + (bar_h - text_h) // 2 - 4

    draw.text((x + 2, y + 2), caption, fill=(0, 0, 0, 200), font=font)  # shadow
    draw.text((x, y), caption, fill=(255, 255, 255), font=font)

    out = image_path.replace(".png", "_cap.png")
    img_rgb.save(out, "PNG")
    return out


def _create_title_card(title: str, author: str, w: int = 1792, h: int = 1024) -> str:
    """Create a dark title card with centred title and author."""
    img = Image.new("RGB", (w, h), (8, 8, 12))
    draw = ImageDraw.Draw(img)

    title_font  = _load_font(80)
    author_font = _load_font(46)

    # Title
    tb = draw.textbbox((0, 0), title, font=title_font)
    draw.text(((w - (tb[2] - tb[0])) // 2, h // 2 - 80), title,
              fill=(255, 255, 255), font=title_font)

    # Author
    author_str = f"by {author}"
    ab = draw.textbbox((0, 0), author_str, font=author_font)
    draw.text(((w - (ab[2] - ab[0])) // 2, h // 2 + 30), author_str,
              fill=(180, 180, 180), font=author_font)

    tmp = tempfile.mktemp(suffix="_title.png")
    img.save(tmp, "PNG")
    return tmp


# ── Video assembly ──────────────────────────────────────────────────────────

def assemble_trailer(
    image_paths: list[str],
    audio_path: str,
    scenes: dict,
    title: str,
    author: str,
    duration: int,
    text_overlay: bool,
    output_path: str,
) -> None:
    try:
        from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
    except ImportError:
        raise ImportError(
            "moviepy is required. Install with: pip install moviepy\n"
            "Also ensure ffmpeg is installed: brew install ffmpeg"
        )

    scene_list   = scenes.get("scenes", [])
    title_card_s = 3                                         # seconds for title card
    scene_s      = (duration - title_card_s) / len(image_paths)

    clips = []
    for i, (img_path, scene) in enumerate(zip(image_paths, scene_list)):
        if text_overlay:
            img_path = _add_caption(img_path, scene.get("caption", ""))

        clip = (
            ImageClip(img_path, duration=scene_s)
            .fadein(0.4)
            .fadeout(0.4)
        )
        clips.append(clip)

    # Title card
    card_path = _create_title_card(title, author)
    clips.append(
        ImageClip(card_path, duration=title_card_s).fadein(0.6)
    )

    video = concatenate_videoclips(clips, method="compose")

    # Attach audio
    audio    = AudioFileClip(audio_path)
    audio    = audio.subclip(0, min(audio.duration, duration)).audio_fadeout(1.5)
    video    = video.set_audio(audio)

    video.write_videofile(
        output_path,
        fps=24,
        codec="libx264",
        audio_codec="aac",
        temp_audiofile=str(Path(output_path).parent / "tmp_audio.m4a"),
        remove_temp=True,
        logger=None,
    )
