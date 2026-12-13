"""Build a narrated English demo from verified product screenshots."""

from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "video"
OUT.mkdir(parents=True, exist_ok=True)

SCENES = [
    ("A clear path from report to response", "Software only. Fictional cases. Human oversight.", "overview.jpg"),
    ("Review incoming requests", "Need prediction, duplicate hints, and human review.", "overview.jpg"),
    ("See the planning tradeoff", "2 urgent requests reached versus 1 in the fictional baseline.", "overview.jpg"),
    ("Support the caller while help arrives", "One tap updates a source-backed checklist and alerts the desk.", "electrical.jpg"),
    ("Suggest, then confirm", "A short keyword hint never sends an update by itself.", "keyword.jpg"),
    ("Know the limits", "No live emergency connection. Validate with responders before use.", "electrical.jpg"),
]


def run(*args):
    subprocess.run(args, check=True, cwd=ROOT)


def font(name, size):
    return ImageFont.truetype(str(Path("C:/Windows/Fonts") / name), size)


def wrap(draw, words, face, max_width):
    lines = []
    line = ""
    for word in words.split():
        test = f"{line} {word}".strip()
        if draw.textbbox((0, 0), test, font=face)[2] > max_width and line:
            lines.append(line)
            line = word
        else:
            line = test
    if line:
        lines.append(line)
    return lines


def frame(index, heading, deck, screenshot):
    canvas = Image.new("RGB", (1920, 1080), "#eaf0e8")
    d = ImageDraw.Draw(canvas)
    d.rectangle((0, 0, 555, 1080), fill="#132721")
    d.ellipse((72, 82, 136, 146), fill="#b9e86d")
    d.text((92, 92), "✳", font=font("seguisym.ttf", 37), fill="#132721")
    d.text((72, 170), "LITTLE BOY'Z", font=font("arialbd.ttf", 29), fill="#b9e86d")
    d.text((72, 208), "RELIEFFLOW", font=font("arialbd.ttf", 45), fill="white")
    d.text((72, 332), f"0{index} / 06", font=font("arialbd.ttf", 25), fill="#b9e86d")
    y = 389
    for line in wrap(d, heading, font("arialbd.ttf", 48), 430):
        d.text((72, y), line, font=font("arialbd.ttf", 48), fill="white")
        y += 65
    y += 31
    for line in wrap(d, deck, font("arial.ttf", 29), 428):
        d.text((72, y), line, font=font("arial.ttf", 29), fill="#d2ded8")
        y += 44
    d.text((72, 990), "SYNTHETIC DEMONSTRATION", font=font("arialbd.ttf", 20), fill="#b9e86d")
    image = Image.open(ROOT / "demo_video" / "assets" / screenshot).convert("RGB")
    image.thumbnail((1320, 840), Image.Resampling.LANCZOS)
    x = 585 + (1305 - image.width) // 2
    y = 105 + (840 - image.height) // 2
    canvas.paste(image, (x, y))
    d.rounded_rectangle((x-4, y-4, x+image.width+4, y+image.height+4), radius=12, outline="#abc0b0", width=3)
    d.text((600, 980), "Explainable planning  •  One-tap update  •  Human review", font=font("arial.ttf", 24), fill="#375145")
    path = OUT / f"scene-{index:02d}.jpg"
    canvas.save(path, quality=92)
    return path


def duration(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nokey=1:noprint_wrappers=1", str(path)],
        text=True, capture_output=True, check=True,
    )
    return float(result.stdout.strip())


run("powershell", "-NoProfile", "-File", str(ROOT / "demo_video" / "voiceover.ps1"), "-OutputDir", str(OUT / "audio"))
clips = []
for i, (heading, deck, screenshot) in enumerate(SCENES, 1):
    image_path = frame(i, heading, deck, screenshot)
    audio_path = OUT / "audio" / f"{i:02d}.wav"
    clip_path = OUT / f"clip-{i:02d}.mp4"
    run("ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "25", "-i", str(image_path),
        "-i", str(audio_path), "-t", str(duration(audio_path) + 0.7),
        "-c:v", "libx264", "-preset", "fast", "-crf", "22", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-shortest", str(clip_path))
    clips.append(clip_path)
manifest = OUT / "concat.txt"
manifest.write_text("".join(f"file '{clip.as_posix()}'\n" for clip in clips), encoding="utf-8")
video_path = OUT / "Little_Boyz_ReliefFlow_English_Demo.mp4"
run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(manifest), "-c", "copy", str(video_path))
print(video_path, video_path.stat().st_size)
