#!/usr/bin/env python3
"""
book-trailer-gen: Generate AI-powered MP4 book trailers.
Usage: python generate_trailer.py --help
"""
import argparse
import os
import sys
from dotenv import load_dotenv

from pipeline.scene_writer import generate_scenes
from pipeline.image_gen import generate_images
from pipeline.audio_proc import process_audio
from pipeline.assembler import assemble_trailer

load_dotenv()


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate an AI-powered book trailer MP4",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # With an existing audio clip
  python generate_trailer.py \\
      --title "Norwegian Wood" --author "Haruki Murakami" \\
      --synopsis "A haunting story of memory and loss in 1960s Tokyo." \\
      --audio samples/clip.mp3 --duration 60 --scenes 5 --text-overlay

  # Generate narration via TTS (no audio file needed)
  python generate_trailer.py \\
      --title "Norwegian Wood" --author "Haruki Murakami" \\
      --synopsis "A haunting story of memory and loss in 1960s Tokyo." \\
      --duration 60 --scenes 5 --text-overlay
        """
    )
    parser.add_argument("--title",    required=True, help="Book title")
    parser.add_argument("--author",   required=True, help="Author name")
    parser.add_argument("--synopsis", required=True, help="1–3 sentence synopsis used to generate scenes")
    parser.add_argument("--audio",    default=None,  help="Path to .mp3/.wav clip. Omit to generate TTS narration.")
    parser.add_argument("--duration", type=int, default=60, choices=[30, 60, 90],
                        help="Trailer duration in seconds (default: 60)")
    parser.add_argument("--scenes",   type=int, default=5, choices=[3, 5, 7],
                        help="Number of scenes (default: 5)")
    parser.add_argument("--text-overlay", action="store_true",
                        help="Add scene captions and a final title card")
    parser.add_argument("--output",   default=None,
                        help="Output file path (default: output/{title}-trailer.mp4)")
    return parser.parse_args()


def main():
    args = parse_args()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY not set. Copy .env.example to .env and add your key.")
        sys.exit(1)

    safe_title = args.title.replace(" ", "-").lower()
    output_path = args.output or f"output/{safe_title}-trailer.mp4"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    print(f"\n🎬  Generating trailer: '{args.title}' by {args.author}")
    print(f"    Duration: {args.duration}s  |  Scenes: {args.scenes}  |  Text overlay: {args.text_overlay}\n")

    print("📝  Writing scenes with GPT-4o...")
    scenes = generate_scenes(
        title=args.title,
        author=args.author,
        synopsis=args.synopsis,
        num_scenes=args.scenes,
        api_key=api_key,
    )

    print(f"🎨  Generating {args.scenes} images with DALL-E 3...")
    image_paths = generate_images(scenes=scenes, api_key=api_key)

    print("🔊  Processing audio...")
    audio_path = process_audio(
        audio_file=args.audio,
        duration=args.duration,
        narration_script=scenes.get("narration_script", ""),
        api_key=api_key,
    )

    print("🎬  Assembling MP4...")
    assemble_trailer(
        image_paths=image_paths,
        audio_path=audio_path,
        scenes=scenes,
        title=args.title,
        author=args.author,
        duration=args.duration,
        text_overlay=args.text_overlay,
        output_path=output_path,
    )

    print(f"\n✅  Done! Trailer saved to: {output_path}\n")


if __name__ == "__main__":
    main()
