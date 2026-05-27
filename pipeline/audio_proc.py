"""
audio_proc.py
Either trims an existing audio file to the target duration,
or generates a TTS narration from the script using OpenAI.
"""
import tempfile
from pathlib import Path
from openai import OpenAI


def process_audio(
    audio_file: str | None,
    duration: int,
    narration_script: str,
    api_key: str,
) -> str:
    tmp_dir = Path(tempfile.mkdtemp(prefix="trailer_audio_"))
    output_path = str(tmp_dir / "narration.mp3")

    if audio_file:
        _trim_audio(audio_file, duration, output_path)
        print(f"    Trimmed '{audio_file}' to {duration}s ✓")
    else:
        _generate_tts(narration_script, output_path, api_key)
        print("    TTS narration generated ✓")

    return output_path


def _trim_audio(source_path: str, duration: int, output_path: str) -> None:
    try:
        from pydub import AudioSegment
    except ImportError:
        raise ImportError(
            "pydub is required for audio trimming. "
            "Install it with: pip install pydub\n"
            "Also ensure ffmpeg is installed: brew install ffmpeg"
        )

    audio = AudioSegment.from_file(source_path)
    target_ms = duration * 1000

    # If clip is shorter than desired, loop it
    if len(audio) < target_ms:
        loops = (target_ms // len(audio)) + 1
        audio = audio * loops

    trimmed = audio[:target_ms].fade_out(2000)
    trimmed.export(output_path, format="mp3")


def _generate_tts(script: str, output_path: str, api_key: str) -> None:
    if not script:
        raise ValueError("No narration script available and no audio file provided.")

    client = OpenAI(api_key=api_key)
    response = client.audio.speech.create(
        model="tts-1",
        voice="nova",
        input=script,
    )
    response.stream_to_file(output_path)
