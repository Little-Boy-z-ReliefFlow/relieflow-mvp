# Devpost project content — Little Boy'z ReliefFlow

**Domain / category:** Machine Learning & AI

**Project title:** Little Boy'z ReliefFlow

**Elevator pitch:** Explainable relief dispatch, with one-tap updates and source-backed steps while help arrives.

## Project story

### Inspiration and problem

When relief teams have limited people and supplies, incoming requests may be fragmented, duplicated, ambiguous or out of order. Treating every message independently or assigning teams in arrival order can delay urgent needs. A second gap appears after the first call: conditions can change before responders arrive. Little Boy'z ReliefFlow connects a transparent first dispatch plan to a source-backed waiting workflow and an update alert for the operations desk.

### What it does

The prototype accepts a report's text, sector and number of people affected. It predicts one of five need categories, flags possible duplicates and holds uncertain or medical reports for review. It computes routes that avoid closed roads, then assigns available teams according to their skills and capacity. A comparison panel shows the same scenario under first-come-first-served. A reviewer can correct a category or confirm that two similar requests are separate. A separate fictional fire incident gives Person A an ordered safety checklist while waiting. One-tap examples cover spreading fire, a blocked exit, injury, electrical sparks or blast, reaching safety and an unclear change. The checklist and incident priority change; the operations desk receives a review alert and event history. An optional keyword hint must be confirmed before sending. Nothing contacts an emergency service.

### How we built it

We trained a character n-gram TF-IDF and logistic regression classifier on 50 curated English examples created during the hackathon. Cosine similarity within a sector and category suggests duplicate reports. A shortest-path search runs on a fictional sector road graph; an exhaustive constrained search chooses one assignment per team, respecting team capabilities and person capacity. The objective rewards urgency and people reached and subtracts estimated travel time. A deterministic incident state machine selects short, ordered checklists adapted from FEMA Ready.gov and American Red Cross guidance. A conservative English/Vietnamese keyword matcher only suggests a listed state; negation and multi-hazard wording are not auto-selected. Flask exposes the planning and incident APIs, and a responsive HTML/CSS/JavaScript dashboard presents the evidence and operator actions.

### What makes it different

The contribution is an inspectable chain from intake to the waiting period: classification -> candidate duplicate and uncertainty review -> feasible routing -> constrained allocation -> source-backed caller checklist -> new incident information for human reassessment. The UI presents the planning tradeoff openly. In the bundled fictional scenario, the optimized plan reaches 2 high-priority requests versus 1 for first-come-first-served, while using more travel time (35.7 versus 24.2 simulated minutes). That is a demonstrable planning choice, not a claim of proven field impact.

### Challenges and lessons

Confidence values from a small text classifier are not calibrated. Similar messages can describe different households. Road data can be wrong or stale. Emergency advice is sensitive to the exact scene. We made review mandatory for uncertain and medical reports, label duplicates as suggestions, expose routes, and use fixed, cited waiting checklists rather than generated instructions. One-tap choices reduce typing under stress; keyword hints require confirmation, and unclear input goes to a person. The fire workflow is a separate simulation and does not automatically redirect relief teams. Safe deployment would require validation by emergency-service partners, representative consented data, security, live road validation and human governance.

### Next steps

Pilot with a relief organization and emergency-service partners using de-identified historical cases; measure category precision/recall, duplicate false positives, route feasibility, time to first decision, update acknowledgment time and equity across neighborhoods. Validate each waiting checklist with qualified local responders before field use. Add verified road feeds, multi-stop dispatch, role-based access and audit logs only after evaluation.

## Built with

Python, Flask, scikit-learn, TF-IDF, logistic regression, cosine similarity, HTML, CSS, JavaScript.

## Links / uploads

- **Solution Report:** `output/pdf/Little_Boyz_ReliefFlow_Solution_Report.pdf`
- **Source code:** this project folder. Publish a GitHub repository or upload the project ZIP if the submission form requires a public link.
- **Demo:** run locally using the README. Do not claim a public demo URL unless it has been deployed and checked.
- **Images:** use a screenshot of the dashboard and the before/after comparison after visual verification.

## Suggested 90-second demo narration

0:00 — “Disaster coordinators receive fragmented requests, but limited teams. ReliefFlow turns those reports into a reviewable plan.”

0:12 — Show the report table: five predicted need categories, a possible duplicate and human-review flags.

0:30 — Open the dispatch plan. Explain skill/capacity constraints and route detour around a closed road.

0:45 — Compare optimized and arrival-order results: 2 versus 1 high-priority cases served in this fictional cycle; explain the increased travel-time tradeoff.

1:02 — Open While help arrives. Tap Electrical sparks or blast. Show the new checklist, critical priority and operations alert. Type “electrical sparks” to show a keyword hint that still needs confirmation.

1:20 — Close with the limitations: synthetic data, no automatic real dispatch or emergency call, local responder validation needed.

## Honest disclosure

All demo reports, places, road closures, teams and outcomes are synthetic. The classification check uses 15 small synthetic cases and does not estimate real-world accuracy. No real emergency action is performed. We used development tools to help implement and edit the software and report; the system architecture, synthetic examples, explanation and submitted claims are reviewed by the team.

The waiting checklist is an educational simulation adapted from FEMA Ready.gov fire guidance and American Red Cross first-aid guidance. It cannot assess a real incident, contact emergency services or replace a dispatcher's instructions.

**Connectivity answer for judges:** The current web prototype requires a connection to its server. A future telephone bridge could receive calls when Wi-Fi or mobile data is down but a cellular voice connection remains available. It cannot function with no cellular signal. A future offline client could show cached general checklists, while unsent updates must be clearly marked until delivery is confirmed.
