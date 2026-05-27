"""
scene_writer.py
Uses GPT-4o to generate cinematic scene descriptions, captions,
a narration script, and a visual style directive for the trailer.
"""
import json
from openai import OpenAI


def generate_scenes(
    title: str,
    author: str,
    synopsis: str,
    num_scenes: int,
    api_key: str,
) -> dict:
    client = OpenAI(api_key=api_key)

    prompt = f"""You are a creative director who specializes in book trailers for literary fiction and non-fiction.

Generate a cinematic trailer concept for:
  Title:    {title}
  Author:   {author}
  Synopsis: {synopsis}

Return a JSON object with EXACTLY this structure:

{{
  "visual_style": "2-sentence description of the overall visual aesthetic — lighting, color palette, illustration style, mood. This will be appended to every DALL-E prompt.",
  "narration_script": "A compelling 3-5 sentence narration script for the trailer voiceover. Should feel like a movie trailer, not a book summary.",
  "scenes": [
    {{
      "dalle_prompt": "A detailed, standalone DALL-E 3 image prompt for this scene. Describe subject, environment, lighting, mood, composition. Do NOT include any text or typography in the image.",
      "caption": "A short, evocative caption for this scene. Maximum 8 words. Sentence case."
    }}
  ]
}}

Rules:
- Return exactly {num_scenes} scenes.
- Each scene must be visually distinct from the others.
- The dalle_prompt should be self-contained — imagine a cinematographer reading it cold.
- The narration_script should feel emotional and cinematic, not like a synopsis.
"""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.85,
    )

    result = json.loads(response.choices[0].message.content)

    # Validate structure
    if "scenes" not in result or len(result["scenes"]) != num_scenes:
        raise ValueError(f"GPT-4o returned {len(result.get('scenes', []))} scenes, expected {num_scenes}")

    return result
