"""Make a full-screen English narrated replay of actual in-app interactions."""

from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
CAPTURE = HERE / "capture"
OUT = ROOT / "output" / "video" / "interaction"
OUT.mkdir(parents=True, exist_ok=True)
SCENES = ["overview", "reports", "dispatch", "electrical", "keyword", "limits"]


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def duration(path):
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nokey=1:noprint_wrappers=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(p.stdout.strip())


run("powershell", "-NoProfile", "-File", str(HERE / "voiceover.ps1"), "-OutputDir", str(OUT / "audio"))
clips = []
for number, scene in enumerate(SCENES, 1):
    images = sorted((CAPTURE / scene).glob("*.jpg"))
    recorded = CAPTURE / f"{scene}.webm"
    if not images and not recorded.exists():
        raise FileNotFoundError(f"No captured browser frames for {scene}")
    audio = OUT / "audio" / f"{number:02d}.wav"
    seconds = duration(audio) + 0.55
    clip = OUT / f"{number:02d}-{scene}.mp4"
    if recorded.exists():
        trim = {"keyword": 3.5, "electrical": 2.5, "limits": 2.5}.get(scene, 0.0)
        speed = seconds / (duration(recorded) - trim)
        source = ["-ss", str(trim), "-i", str(recorded)]
        video_filter = f"[0:v]setpts={speed:.8f}*PTS,scale=1920:-2:flags=lanczos,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x132721,fps=25[v];[1:a]apad[a]"
    else:
        frame_rate = len(images) / seconds
        source = ["-framerate", f"{frame_rate:.8f}", "-i", str(CAPTURE / scene / "%04d.jpg")]
        video_filter = "[0:v]scale=1920:-2:flags=lanczos,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x132721,fps=25[v];[1:a]apad[a]"
    run("ffmpeg", "-y", "-loglevel", "error", *source, "-i", str(audio),
        "-filter_complex", video_filter, "-map", "[v]", "-map", "[a]", "-t", f"{seconds:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", str(clip))
    clips.append(clip)
    print(f"{scene}: {'recorded interaction' if recorded.exists() else f'{len(images)} captured frames'}, {seconds:.1f} seconds")

manifest = OUT / "concat.txt"
manifest.write_text("".join(f"file '{clip.as_posix()}'\n" for clip in clips), encoding="utf-8")
finished = HERE / "Little_Boyz_ReliefFlow_Interaction_Demo.mp4"
run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(manifest), "-c", "copy", str(finished))
print(finished, finished.stat().st_size, "bytes", f"{duration(finished):.1f} seconds")
