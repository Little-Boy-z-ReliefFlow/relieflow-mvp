param([string]$OutputDir = "output/video/audio")

Add-Type -AssemblyName System.Speech
New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
$lines = @(
  "Little Boyz ReliefFlow is a software-only prototype for relief teams. It connects incoming reports, a reviewable dispatch plan, and support for a caller while help is on the way. Every case in this demo is fictional.",
  "The system groups thirteen reports into five need categories. Possible duplicates, medical reports, and uncertain predictions stay visible for human review. No recommendation becomes an automatic dispatch.",
  "The plan respects team skills, capacity, and road closures. In our fictional example it reaches two high-priority requests, compared with one using arrival order. It also takes more travel time, and the dashboard shows that tradeoff openly.",
  "After Person A reports a fire, an ordered checklist gives short steps based on published safety guidance. If electrical sparks or a blast appear, one tap changes the checklist and raises a review alert for the operations desk.",
  "When typing is possible, a few words can suggest a listed situation. Here, a Vietnamese phrase suggests an electrical hazard. The caller must confirm before any update is sent; unclear reports go to a person.",
  "This prototype does not call emergency services or confirm a rescue. A future voice bridge may work without Wi-Fi when cellular voice still works. With no signal, a call cannot reach the service. Real deployment requires local responder validation."
)

$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$synth.SelectVoice('Microsoft Zira Desktop')
$synth.Rate = -1
for ($i = 0; $i -lt $lines.Count; $i++) {
  $path = Join-Path $OutputDir ('{0:D2}.wav' -f ($i + 1))
  $synth.SetOutputToWaveFile($path)
  $synth.Speak($lines[$i])
  $synth.SetOutputToNull()
  Write-Output "$path"
}
$synth.Dispose()
