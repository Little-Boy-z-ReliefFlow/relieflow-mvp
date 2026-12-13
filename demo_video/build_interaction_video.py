"""Make a full-screen English narrated replay of actual in-app interactions."""

from pathlib import Path
import subprocess
import wave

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
audio_parts = []
for number, scene in enumerate(SCENES, 1):
    images = sorted((CAPTURE / scene).glob("*.jpg"))
    recorded = CAPTURE / f"{scene}.webm"
    if not images and not recorded.exists():
        raise FileNotFoundError(f"No captured browser frames for {scene}")
    audio = OUT / "audio" / f"{number:02d}.wav"
    audio_parts.append(audio)
    seconds = duration(audio) + 0.55
    clip = OUT / f"{number:02d}-{scene}.mp4"
    if recorded.exists():
        trim = {"keyword": 3.5, "electrical": 2.5, "limits": 2.5}.get(scene, 0.0)
        speed = seconds / (duration(recorded) - trim)
        source = ["-ss", str(trim), "-i", str(recorded)]
        video_filter = f"setpts={speed:.8f}*PTS,scale=1920:-2:flags=lanczos,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x132721,fps=25"
    else:
        frame_rate = len(images) / seconds
        source = ["-framerate", f"{frame_rate:.8f}", "-i", str(CAPTURE / scene / "%04d.jpg")]
        video_filter = "scale=1920:-2:flags=lanczos,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x132721,fps=25"
    run("ffmpeg", "-y", "-loglevel", "error", *source,
        "-vf", video_filter, "-an", "-t", f"{seconds:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        str(clip))
    clips.append(clip)
    print(f"{scene}: {'recorded interaction' if recorded.exists() else f'{len(images)} captured frames'}, {seconds:.1f} seconds")

manifest = OUT / "concat.txt"
manifest.write_text("".join(f"file '{clip.as_posix()}'\n" for clip in clips), encoding="utf-8")
finished = HERE / "Little_Boyz_ReliefFlow_Interaction_Demo.mp4"
video_only = OUT / "video-only.mp4"
run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(manifest), "-c", "copy", str(video_only))

# Build one continuous PCM track and encode it once. This prevents AAC splice noise.
continuous = OUT / "clean-voiceover.wav"
with wave.open(str(continuous), "wb") as result:
    result.setnchannels(1)
    result.setsampwidth(2)
    result.setframerate(22050)
    for part in audio_parts:
        with wave.open(str(part), "rb") as source:
            assert source.getnchannels() == 1 and source.getsampwidth() == 2 and source.getframerate() == 22050
            result.writeframes(source.readframes(source.getnframes()))
        result.writeframes(bytes(2 * round(0.55 * 22050)))

run("ffmpeg", "-y", "-loglevel", "error", "-i", str(video_only), "-i", str(continuous),
    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
    "-ar", "44100", "-af", "highpass=f=100,lowpass=f=8500,afftdn=nf=-38,alimiter=limit=0.92",
    "-shortest", "-movflags", "+faststart", str(finished))
print(finished, finished.stat().st_size, "bytes", f"{duration(finished):.1f} seconds")
