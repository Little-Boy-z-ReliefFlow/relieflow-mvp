param([string]$OutputDir = "output/video/audio")

Add-Type -AssemblyName System.Speech
New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
$lines = @(
  "Little Boyz ReliefFlow connects relief reports to a reviewable response plan. All cases shown here are fictional.",
  "A text model suggests each need. Duplicate and medical reports remain for human review. Here, an operator verifies that two similar requests are separate.",
  "The plan respects skills, capacity, and closed roads. It reaches two urgent requests instead of one in this fictional comparison, with more travel time.",
  "Person A reports a fire. When electrical sparks appear, one tap replaces the waiting checklist and flags the operations desk. The caller marks a step complete, and the desk acknowledges the alert.",
  "Typing electrical sparks suggests a matching hazard, but nothing changes until the caller confirms it. Ambiguous input goes to a person.",
  "This demo cannot call emergency services. A future voice bridge needs working cellular service. Real deployment requires validation by local responders."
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
