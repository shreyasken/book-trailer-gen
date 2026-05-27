"""
image_gen.py
Generates one DALL-E 3 image per scene and saves them to a temp directory.
"""
import tempfile
import requests
from pathlib import Path
from openai import OpenAI


def generate_images(scenes: dict, api_key: str) -> list[str]:
    client = OpenAI(api_key=api_key)
    visual_style = scenes.get("visual_style", "")
    scene_list = scenes.get("scenes", [])

    tmp_dir = Path(tempfile.mkdtemp(prefix="trailer_imgs_"))
    image_paths = []

    for i, scene in enumerate(scene_list):
        full_prompt = (
            f"{scene['dalle_prompt']} "
            f"Visual style: {visual_style} "
            f"Cinematic wide-format composition, no text or typography."
        )

        response = client.images.generate(
            model="dall-e-3",
            prompt=full_prompt,
            size="1792x1024",
            quality="standard",
            n=1,
        )

        image_url = response.data[0].url
        img_data = requests.get(image_url, timeout=60)
        img_data.raise_for_status()

        img_path = tmp_dir / f"scene_{i:02d}.png"
        img_path.write_bytes(img_data.content)
        image_paths.append(str(img_path))
        print(f"    Scene {i + 1}/{len(scene_list)} ✓")

    return image_paths
