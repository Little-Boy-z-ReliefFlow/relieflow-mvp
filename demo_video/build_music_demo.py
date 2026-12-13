"""Render the interactive demo with licensed music and English captions, no voiceover."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
SOURCE = HERE / "Little_Boyz_ReliefFlow_Interaction_Demo.mp4"
MUSIC = ROOT / "output" / "video" / "music" / "we_will_be_okay_mixkit.mp3"
CAPTIONS = HERE / "english_captions.srt"
FINISHED = HERE / "Little_Boyz_ReliefFlow_Music_Demo.mp4"

if not MUSIC.exists():
    raise FileNotFoundError("Download the licensed track to " + str(MUSIC))

# The source video's audio is deliberately omitted. The music remains at its
# original quiet level (about -24.5 LUFS), with only short entry/exit fades.
subtitles = "subtitles=demo_video/english_captions.srt:force_style='FontName=Arial,FontSize=10,PrimaryColour=&H00FFFFFF,OutlineColour=&H00132721,Outline=1,Shadow=0,Alignment=2,MarginV=12'"
subprocess.run([
    "ffmpeg", "-y", "-loglevel", "error", "-i", str(SOURCE), "-i", str(MUSIC),
    "-map", "0:v", "-map", "1:a", "-vf", subtitles,
    "-af", "afade=t=in:st=0:d=2,afade=t=out:st=69.5:d=4",
    "-t", "73.52", "-c:v", "libx264", "-preset", "fast", "-crf", "20",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
    "-movflags", "+faststart", str(FINISHED),
], cwd=ROOT, check=True)
print(FINISHED, FINISHED.stat().st_size)
