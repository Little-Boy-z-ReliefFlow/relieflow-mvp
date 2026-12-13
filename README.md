# Little Boy'z ReliefFlow

**Explainable relief triage, dispatch planning and caller support while help arrives, built entirely in software.**

This is a synthetic student prototype for the Machine Learning & AI domain of the Global AI and Robotics Hackathon 2026. It does not receive real emergency requests or send real dispatches.

## What the demo shows

1. Thirteen fictional reports arrive with free-text descriptions, sector and people affected.
2. A character n-gram TF-IDF and logistic regression model predicts one of five needs: medical, evacuation, clean water, food or shelter.
3. Possible duplicates, low confidence predictions and medical reports are held for human review. The reviewer can correct a category and confirm that a duplicate is unique.
4. A road graph excludes closed roads. Shortest paths estimate travel time.
5. A constrained exhaustive search assigns up to one request to each of three teams, respecting skill and capacity constraints. It maximizes an urgency-weighted score less travel cost.
6. A first-come-first-served baseline uses the same teams and road conditions. The dashboard compares the two plans.
7. A separate fictional fire call shows what happens after the initial request. Person A sees a short, ordered checklist drawn from published safety guidance. One-tap examples cover spreading fire, a blocked exit, an injury, electrical sparks or blast, reaching safety, and an unclear change. The checklist and incident priority change, and the operations desk receives a review alert. A reviewer can acknowledge the update. This is a workflow simulation, not a live fire dispatch.

## Try the waiting flow

Open **While help arrives** on the dashboard. Start with Person A's fire report, then tap **Exit blocked by smoke**. The caller checklist switches to the blocked-exit branch, priority rises from high to critical, and the operations panel flags a new update. Mark a step done, acknowledge the update, or reset the scenario. Tap **Electrical sparks or blast** to see the electrical-hazard branch. Only listed scenarios are accepted; the app does not generate improvised emergency advice.

The optional keyword box accepts a few English or Vietnamese words and suggests one listed scenario. For example, `electrical sparks` suggests **Electrical sparks or blast**. The user must press **Confirm** before the incident changes. Negated or multi-hazard wording produces no automatic selection; the user can tap **I am not sure what changed** for human review. This is a deliberately limited hint system, not understanding of free-form emergency reports.

The checklist is adapted from [FEMA Ready.gov fire guidance](https://www.ready.gov/sites/default/files/2025-04/step_fires_instructor-guide.pdf), [American Red Cross check–call–care guidance](https://www.redcross.org/take-a-class/resources/articles/the-three-cs-of-first-aid-check-call-care), and [Red Cross electrical-hazard advice](https://www.redcross.org/local/florida/south-florida/about-us/news-and-events/news/fire-prevention-week-20-ways-help-you-prevent-home-fire-south-fl.html). These are general references. In a real emergency, call the local emergency number and follow the dispatcher and responders.

## Connectivity boundary

The current web demo needs a connection to its Flask server to send an update. A future telephone bridge could receive a normal voice call when mobile data or Wi-Fi is unavailable **if cellular voice service still works**. Speech recognition would only transcribe or suggest a listed situation, with a human dispatcher retaining control. It cannot bypass a complete loss of cellular signal. A later offline client could cache general safety checklists locally, but could not claim an update was delivered until a connection is restored. [FEMA's emergency communications material](https://www.ready.gov/sites/default/files/2020-08/cert_emergencycommunications_pm_100615.pdf) notes that cell phones rely on towers and that both voice and text can fail when networks are damaged or overloaded.

## Run

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000> or the [live demo](https://little-boyz-reliefflow.vercel.app/). No API key or hardware is needed. Fictional changes are kept in a signed browser cookie, so they survive a reload and remain separate for each browser. Clearing site cookies resets the demo.

## English narrated demo

The [English narrated interaction demo](demo_video/Little_Boyz_ReliefFlow_Interaction_Demo.mp4) shows actual navigation, human review, a one-tap electrical update, and keyword confirmation in the working prototype. Its source frames and build scripts are in `demo_video/`.

## Verify

```powershell
python -m unittest -v test_app
python benchmark.py
```

The classifier's 15/15 accuracy on a small, independently written **synthetic** check is a software smoke test, not evidence of field accuracy. The exact triage confidence and similarity thresholds require calibration on representative, consented data before use.

## Current demonstration result

With the bundled scenario, both plans assign three teams. The optimized plan reaches **2 high-priority reports**, versus **1** under first-come-first-served. Its weighted objective is **79.0**, versus **62.0** for the baseline. The optimized plan requires more travel (35.7 versus 24.2 simulated minutes), which is an explicit tradeoff for prioritizing urgent needs. All numbers are from fictional inputs and simple geometric road weights.

## Scope and limitations

- A human must validate reports and approve any actual action. This app has no dispatch or emergency-call integration. The fire incident and its priority are a separate simulation, not an input to the relief-team optimizer.
- The classifier is trained on 50 curated English examples. It is not multilingual or validated on real reports. The predicted probability is not calibrated confidence.
- Duplicates are candidate matches, never claims of fraud. A reviewer can override them.
- Road travel weights are illustrative, based on fictional sector coordinates. Production would use verified, current road data and operator confirmation.
- This single-cycle optimizer assigns at most one request per team. A deployed system needs multi-stop routing, shifts, inventory, accessibility and fairness testing.
- The demo uses a signed browser cookie and has no login or shared operations database. Do not enter personal or real emergency data. Browser changes are limited to five new reports per session.
- Waiting checklists cover only the demonstrated fire branches. They do not assess a real scene, personalize medical advice, confirm that help is on its way or estimate arrival time.
- Keyword matching is intentionally conservative: negations, multiple hazards and unmatched descriptions are not automatically turned into a status update. The user must confirm a hint or choose an explicit button.

## Repository map

- `app.py`: model, triage, duplicate detection, routing and dispatch API.
- `bridge.py`: source-backed waiting checklists and incident update state machine.
- `templates/index.html`, `static/`: interactive dashboard.
- `test_app.py`: behavioral tests for the planning, duplicates, closure and review flows.
- `benchmark.py`: transparent small synthetic classifier check.
- [`docs/Little_Boyz_ReliefFlow_Solution_Report.pdf`](docs/Little_Boyz_ReliefFlow_Solution_Report.pdf): submission-ready report.
- `DEVPOST_SUBMISSION.md`: copy-ready project fields and demo script.
