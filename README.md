# Book Trailer Generator

A lean CLI tool that turns a book synopsis into a cinematic MP4 trailer — AI-generated scenes, narration, and optional text overlays, assembled automatically.

**Input:** book title, author, synopsis, and three parameters.
**Output:** a ready-to-share `.mp4` file.

---

## Demo

> **[Add a sample output MP4 / GIF here]**

---

## How It Works

```
Synopsis + parameters
        ↓
GPT-4o writes N scene descriptions + narration script
        ↓
DALL-E 3 generates one cinematic image per scene
        ↓
Audio: trim your clip  OR  generate TTS narration
        ↓
Pillow burns in captions → MoviePy assembles the MP4
```

---

## Parameters

| Flag | Options | Description |
|------|---------|-------------|
| `--duration` | `30`, `60`, `90` | Trailer length in seconds |
| `--scenes` | `3`, `5`, `7` | Number of scenes (= number of AI images) |
| `--text-overlay` | flag | Add scene captions + title card at the end |
| `--audio` | file path | Use an existing `.mp3`/`.wav` clip. Omit to auto-generate TTS. |

---

## Quickstart

### 1. Prerequisites

Install [ffmpeg](https://ffmpeg.org/) — required by MoviePy and pydub:
```bash
brew install ffmpeg          # macOS
sudo apt install ffmpeg      # Ubuntu/Debian
```

### 2. Clone and install

```bash
git clone https://github.com/shreyasken/book-trailer-gen.git
cd book-trailer-gen
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure

```bash
cp .env.example .env
# Add your OpenAI API key to .env
```

Get your key at [platform.openai.com/api-keys](https://platform.openai.com/api-keys).
Costs per trailer: ~$0.25–$0.60 depending on scene count (DALL-E 3 + GPT-4o + TTS).

### 4. Generate a trailer

```bash
# With existing audio
python generate_trailer.py \
    --title "Norwegian Wood" \
    --author "Haruki Murakami" \
    --synopsis "A haunting coming-of-age story set in 1960s Tokyo, where a young student navigates grief, memory, and desire." \
    --audio samples/clip.mp3 \
    --duration 60 --scenes 5 --text-overlay

# Without audio (TTS narration generated automatically)
python generate_trailer.py \
    --title "Norwegian Wood" \
    --author "Haruki Murakami" \
    --synopsis "A haunting coming-of-age story set in 1960s Tokyo." \
    --duration 60 --scenes 5 --text-overlay
```

Output lands in `output/norwegian-wood-trailer.mp4`.

---

## Project Structure

```
book-trailer-gen/
├── generate_trailer.py       # CLI entry point
├── pipeline/
│   ├── scene_writer.py       # GPT-4o → scene descriptions + narration script
│   ├── image_gen.py          # DALL-E 3 → one image per scene
│   ├── audio_proc.py         # Trim existing clip OR generate TTS
│   └── assembler.py          # Pillow text overlay + MoviePy assembly
├── samples/                  # Put test audio clips here
├── output/                   # Generated MP4s (gitignored)
├── .env.example
└── requirements.txt
```

---

## Product Thinking

### Why I built this

At Audible, one of the persistent gaps I saw was the cost of content marketing for mid-list titles. A major publisher can commission a professionally produced book trailer — voice talent, stock footage, motion graphics — but for the long tail of titles (thousands of audiobooks released each year), that investment doesn't pencil out. The result: most audiobooks launch with no video presence at all, even as short-form video becomes the dominant discovery surface on every platform.

This tool is a working prototype of what an automated trailer pipeline could look like: give it a synopsis and an audio clip, and it produces something shareable in under two minutes at a cost of under a dollar.

### The parameters are the product

The decision to expose exactly three parameters — duration, scenes, text overlay — wasn't arbitrary. It reflects a real product constraint: the people who would use this tool (editorial assistants, marketing coordinators, author services teams) are not video editors. Every additional parameter is a decision they have to make, a reason to abandon the flow.

Three parameters means three choices. That's a form, not a tool.

### What the pipeline reveals about AI product design

Each step in this pipeline has a different failure mode and a different tolerance for error:

- **GPT-4o scene generation** can be retried cheaply if the output is off. Cost: ~$0.01.
- **DALL-E 3 image generation** is expensive to retry ($0.04/image) and the output is non-deterministic. This is where prompt engineering ROI is highest.
- **Audio trimming** is deterministic and cheap but requires the user to have already made a curatorial judgment (which excerpt is the right one).
- **Assembly** is purely mechanical but fragile — ffmpeg version mismatches, codec issues, and file path edge cases are where real-world usage breaks down.

Understanding where variability lives in a pipeline — and designing fallbacks accordingly — is the core skill in shipping AI-native products. This prototype makes that visible.

### What I'd build next

The meaningful next version isn't more parameters — it's a **feedback loop**. Generate three trailer variants from the same synopsis, let a user (or an A/B test) pick the one that performs, and use that signal to tune the scene-writing prompt over time. After a few thousand trailers, you'd have a model of what converts — not just what looks good.

---

## Extending This

| Idea | What it unlocks |
|------|-----------------|
| Background music via Suno/ElevenLabs | Fuller production value |
| Whisper transcription of input audio | Auto-generate synopsis from audio — remove the text input requirement |
| Batch mode (`--titles-csv`) | Process a full publisher catalog overnight |
| Style presets (`--style thriller/literary/romance`) | Genre-matched visual aesthetics without prompt engineering |

---

## License

MIT
