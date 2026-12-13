"""Build the submission-ready solution report from verified demo values."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
    KeepTogether, HRFlowable,
)

import app

OUT = Path("output/pdf/Little_Boyz_ReliefFlow_Solution_Report.pdf")
OUT.parent.mkdir(parents=True, exist_ok=True)
plan = app.plan()
assert plan["metrics"]["high_priority"] == 2
assert plan["baseline_metrics"]["high_priority"] == 1

INK = colors.HexColor("#18332c")
GREEN = colors.HexColor("#4c8257")
PALE = colors.HexColor("#e8f2e5")
GRAY = colors.HexColor("#566660")
LIGHT = colors.HexColor("#edf1ed")
ORANGE = colors.HexColor("#d47755")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="KickerRF", fontName="Helvetica-Bold", fontSize=8, leading=12, textColor=GREEN, spaceAfter=9, uppercase=True))
styles.add(ParagraphStyle(name="CoverTitleRF", fontName="Helvetica-Bold", fontSize=34, leading=38, textColor=INK, spaceAfter=13))
styles.add(ParagraphStyle(name="DeckRF", fontName="Helvetica", fontSize=14, leading=21, textColor=GRAY, spaceAfter=19))
styles.add(ParagraphStyle(name="HeadRF", fontName="Helvetica-Bold", fontSize=16, leading=20, textColor=INK, spaceBefore=15, spaceAfter=8))
styles.add(ParagraphStyle(name="SubRF", fontName="Helvetica-Bold", fontSize=10, leading=14, textColor=INK, spaceBefore=10, spaceAfter=5))
styles.add(ParagraphStyle(name="BodyRF", fontName="Helvetica", fontSize=9, leading=14, textColor=GRAY, spaceAfter=7))
styles.add(ParagraphStyle(name="SmallRF", fontName="Helvetica", fontSize=7.5, leading=11.5, textColor=GRAY, spaceAfter=5))
styles.add(ParagraphStyle(name="MetricRF", fontName="Helvetica-Bold", fontSize=22, leading=27, textColor=INK, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="MetricLabelRF", fontName="Helvetica", fontSize=7, leading=10, textColor=GRAY, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="CellRF", fontName="Helvetica", fontSize=8, leading=11, textColor=INK))
styles.add(ParagraphStyle(name="CellWhiteRF", fontName="Helvetica-Bold", fontSize=8, leading=11, textColor=colors.white))

P = lambda text, style="BodyRF": Paragraph(text, styles[style])
story = []

story += [Spacer(1, 27*mm), P("GLOBAL AI &amp; ROBOTICS HACKATHON 2026  /  MACHINE LEARNING &amp; AI", "KickerRF"),
          P("Little Boy'z ReliefFlow", "CoverTitleRF"),
          P("From fragmented reports to a human-reviewed relief plan and safer waiting guidance.", "DeckRF"),
          HRFlowable(width="100%", thickness=1.5, color=GREEN), Spacer(1, 12*mm)]

metrics = Table([[
    [P("13", "MetricRF"), P("fictional reports", "MetricLabelRF")],
    [P("5", "MetricRF"), P("need categories", "MetricLabelRF")],
    [P("3", "MetricRF"), P("teams per cycle", "MetricLabelRF")],
]], colWidths=[54*mm]*3)
metrics.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), PALE), ("BOX", (0,0), (-1,-1), .5, LIGHT),
                             ("VALIGN", (0,0), (-1,-1), "MIDDLE"), ("TOPPADDING", (0,0), (-1,-1), 11),
                             ("BOTTOMPADDING", (0,0), (-1,-1), 11)]))
story += [metrics, Spacer(1, 12*mm), P("Executive summary", "HeadRF"),
          P("Relief coordinators may receive duplicate, vague and time-sensitive requests while available teams have different skills and capacities. Conditions may also change after the first call. Little Boy'z ReliefFlow demonstrates a software-only decision-support pipeline that classifies requests, produces a constrained first dispatch plan and connects a fictional caller to source-backed steps while help is awaited. A human retains authority over any real-world action."),
          P("The bundled fictional scenario reaches <b>2 high-priority requests</b> in one cycle, compared with <b>1</b> under first-come-first-served. The optimized plan travels farther, an explicit tradeoff for urgency. These values are simulation outputs, not field impact estimates."),
          Spacer(1, 5*mm), P("All reports, locations, teams and roads are synthetic. This prototype does not connect to any emergency service.", "SmallRF"),
          PageBreak()]

story += [P("01  /  PROBLEM &amp; SOLUTION", "KickerRF"), P("A clear decision chain", "HeadRF"),
          P("<b>Problem.</b> Arrival order is a weak proxy for urgency. Similar messages may describe one incident or separate households. Scarce teams must also respect skill, capacity and road constraints. A coordinator needs a concise plan with reasons and a way to correct the input."),
          P("<b>User.</b> A relief operations coordinator planning the next dispatch cycle. ReliefFlow is an aid to that person's judgment, not an autonomous emergency operator."),
          P("Architecture", "SubRF")]

arch = Table([[P("INPUT", "CellWhiteRF"), P("UNDERSTAND", "CellWhiteRF"), P("VERIFY", "CellWhiteRF"), P("PLAN", "CellWhiteRF"), P("DECIDE", "CellWhiteRF")],
              [P("Report text,<br/>sector, people", "CellRF"), P("ML need category<br/>and score", "CellRF"), P("Duplicate / uncertainty<br/>review", "CellRF"), P("Shortest path +<br/>team allocation", "CellRF"), P("Operator checks<br/>and approves", "CellRF")]],
             colWidths=[32.4*mm]*5)
arch.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),INK),("BACKGROUND",(0,1),(-1,1),PALE),
                          ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LINEBELOW",(0,0),(-1,0),1,GREEN),
                          ("LEFTPADDING",(0,0),(-1,-1),8),("RIGHTPADDING",(0,0),(-1,-1),6),
                          ("TOPPADDING",(0,0),(-1,-1),11),("BOTTOMPADDING",(0,0),(-1,-1),11)]))
story += [arch, Spacer(1, 6*mm), P("Technical design", "SubRF"),
          P("<b>Text model:</b> 50 curated English training examples; character 3-5 gram TF-IDF; balanced logistic regression; five classes: medical, evacuation, clean water, food and shelter. This is a modest but real, reproducible ML component. A category can be corrected by a reviewer."),
          P("<b>Verification:</b> cosine similarity suggests duplicates only when sector and predicted category agree. Medical reports, low model scores and ambiguous wording enter a human-review queue. Similarity is not proof that a request is false."),
          P("<b>Routing and allocation:</b> a shortest-path search excludes closed edges in a seven-sector fictional road graph. Each team has a skill set and maximum people capacity. Exhaustive constrained search evaluates feasible one-request-per-team assignments and maximizes severity x 12 + min(people, 8) x 0.7 - travel minutes x 0.85. These weights are illustrative and adjustable, not learned from field outcomes."),
          P("<b>Baseline:</b> first-come-first-served considers reports in arrival order, uses the nearest eligible free team and obeys the same road, skill and capacity constraints."),
          PageBreak()]

story += [P("02  /  EVALUATION", "KickerRF"), P("Evidence and tradeoffs", "HeadRF"),
          P("All figures below are generated from the bundled fictional scenario. They show that the software behaves as intended for this case; they do not predict real-world performance."),
          ]
comparison = Table([[P("Metric", "CellWhiteRF"), P("ReliefFlow", "CellWhiteRF"), P("Arrival order", "CellWhiteRF")],
                    [P("Teams assigned", "CellRF"), P(str(plan["metrics"]["served"]), "CellRF"), P(str(plan["baseline_metrics"]["served"]), "CellRF")],
                    [P("High-priority requests reached", "CellRF"), P(str(plan["metrics"]["high_priority"]), "CellRF"), P(str(plan["baseline_metrics"]["high_priority"]), "CellRF")],
                    [P("Simulated travel minutes", "CellRF"), P(str(plan["metrics"]["travel_minutes"]), "CellRF"), P(str(plan["baseline_metrics"]["travel_minutes"]), "CellRF")],
                    [P("Urgency-weighted objective", "CellRF"), P(str(plan["metrics"]["objective"]), "CellRF"), P(str(plan["baseline_metrics"]["objective"]), "CellRF")]],
                   colWidths=[70*mm,46*mm,46*mm])
comparison.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),INK),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,PALE]),
                                ("LINEBELOW",(0,-1),(-1,-1),.5,LIGHT),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                                ("TOPPADDING",(0,0),(-1,-1),9),("BOTTOMPADDING",(0,0),(-1,-1),9)]))
story += [comparison, Spacer(1, 5*mm),
          P("The urgency gain comes with more simulated travel. In a real deployment, operators would set acceptable tradeoffs, verify available resources and confirm road access before dispatch."),
          P("Software checks", "SubRF"),
          P("Nine behavioral tests pass: constrained planning, duplicate handling, road changes, human correction, incident updates, input validation, keyword ambiguity, electrical-hazard steps and browser-session persistence. A separate 15-case synthetic classifier check scores 15/15. Its examples are small and similar in style to training data, so this is only a smoke test; it is <b>not</b> a credible estimate of accuracy on real messages."),
          P("Responsible use and failure modes", "SubRF"),
          P("<b>Missed urgency:</b> model scores are uncalibrated; ambiguous and medical cases are held for review. A real service must also offer direct human escalation.<br/><b>Duplicate error:</b> false matches can hide genuine households; candidates stay visible and can be marked unique.<br/><b>Bad roads or capacity:</b> the graph and team data are fictional; operational inputs require live verification.<br/><b>Privacy and security:</b> this prototype stores fictional changes in a browser cookie and has no accounts or shared database; do not enter real personal data. Production needs access controls, retention limits and an audit trail.<br/><b>Fairness:</b> the current score does not guarantee equitable coverage across neighborhoods. A pilot must measure and constrain disparities."),
          PageBreak()]

story += [P("03  /  PRACTICAL DELIVERY", "KickerRF"), P("A credible path to use", "HeadRF"),
          P("Prototype scope", "SubRF"),
          P("The working Flask web app runs locally and on Vercel without an API key, robotics hardware or external data feed. It includes report intake, ML classification, possible-duplicate review, road toggles, constrained planning, an arrival-order comparison, operator corrections and a fictional fire-call waiting workflow. It deliberately performs no real dispatch or emergency call."),
          P("Pilot plan", "SubRF"),
          P("<b>1. Data agreement:</b> obtain de-identified, consented historical reports and an agreed need taxonomy from a relief partner.<br/><b>2. Model and workflow validation:</b> evaluate per-class precision/recall, duplicate false positives, review workload and the time needed for a coordinator to make a decision.<br/><b>3. Operations integration:</b> replace fictional travel weights with verified road data and authenticated team availability; add role-based access, logs, and explicit final approval.<br/><b>4. Controlled pilot:</b> shadow real coordinators first. Compare recommendations with expert decisions; track urgent-case coverage and equity by area before operational use."),
          P("Why this fits the challenge", "SubRF"),
          P("<b>Problem understanding and originality:</b> combines intake quality, duplicate uncertainty, routing and allocation in one inspectable workflow.<br/><b>Technical architecture:</b> working ML classifier plus graph routing, constrained search, API and responsive decision interface.<br/><b>Feasibility:</b> software-only, reproducible locally, with a small realistic pilot path and explicit limits. The demo and this report expose assumptions rather than hiding them."),
          P("Reproduce the demonstration", "SubRF"),
          P("Install Python dependencies from <b>requirements.txt</b>, run <b>python app.py</b>, then open <b>http://127.0.0.1:5000</b>. The live demo and GitHub source are linked on Devpost. Run <b>python -m unittest -v test_app</b> and <b>python benchmark.py</b> for verification. Clearing browser site cookies restores the fictional scenario."),
          Spacer(1, 12*mm), HRFlowable(width="100%", thickness=.8, color=LIGHT), Spacer(1, 4*mm),
          P("Challenge source: Global AI and Robotics Hackathon 2026, Devpost — https://aimlhacktathon2026.devpost.com/ and https://aimlhacktathon2026.devpost.com/rules", "SmallRF"),
          P("Little Boy'z ReliefFlow / Solution Report / 13 December 2026", "SmallRF"), PageBreak()]

story += [P("04  /  WHILE HELP ARRIVES", "KickerRF"), P("A safe bridge between call and arrival", "HeadRF"),
          P("A fictional Person A reports a building fire. The caller view gives ordered, source-backed actions. One-tap examples cover spreading fire, a blocked exit, injury, electrical sparks or blast, reaching safety and an unclear change. The checklist switches to the selected branch; the operations desk receives an event and human-review alert. This is an event-handling demonstration, not a live emergency connection."),
          P("Demonstrated incident states", "SubRF")]

states = Table([[P("SCENE", "CellWhiteRF"), P("CALLER VIEW", "CellWhiteRF"), P("OPERATIONS VIEW", "CellWhiteRF")],
                [P("Fire reported", "CellRF"), P("Call the local emergency number; leave via a safe exit; stay outside.", "CellRF"), P("High priority; waiting for updates.", "CellRF")],
                [P("Exit blocked", "CellRF"), P("Tell dispatcher the exact location; avoid a hot door; use another safe exit only if available.", "CellRF"), P("Critical; new event and review alert.", "CellRF")],
                [P("Injury reported", "CellRF"), P("Tell dispatcher; care only if the scene is safe and within training.", "CellRF"), P("Critical; new event and review alert.", "CellRF")],
                [P("Electrical hazard", "CellRF"), P("Move away from damaged equipment; leave if fire or smoke; do not touch wires.", "CellRF"), P("Critical; new event and review alert.", "CellRF")],
                [P("Unclear change", "CellRF"), P("Report only what can be observed; say when unsure; follow dispatcher.", "CellRF"), P("Critical; ask a person to assess.", "CellRF")],
                [P("Caller outside", "CellRF"), P("Stay outside; update dispatcher on anyone still inside.", "CellRF"), P("Monitor caller status; fire response still unconfirmed.", "CellRF")]],
               colWidths=[36*mm,76*mm,50*mm])
states.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),INK),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,PALE]),
                            ("VALIGN",(0,0),(-1,-1),"TOP"),("TOPPADDING",(0,0),(-1,-1),9),
                            ("BOTTOMPADDING",(0,0),(-1,-1),9)]))
story += [states, Spacer(1, 6*mm), P("Safety architecture", "SubRF"),
          P("A deterministic state machine accepts six one-tap updates and returns a fixed checklist for the selected scene. Each step links to public guidance. A conservative English/Vietnamese keyword matcher only suggests a listed situation: the caller must confirm it. Negations, multiple hazards and unmatched wording do not automatically change status. The desk can acknowledge each update. No generative model creates emergency instructions. The waiting flow is separate from the relief-team optimizer."),
          P("Source and boundary", "SubRF"),
          P("Checklist language is adapted from FEMA Ready.gov fire-safety material and American Red Cross check-call-care guidance. These general sources do not substitute for local protocol or scene-specific instructions. In a real emergency, call the local emergency number and follow the dispatcher and responders. A pilot would require local fire-service review, multilingual testing, accessibility work, authentication, privacy controls and evidence that incident updates reach the correct agency."),
          P("FEMA Ready.gov: https://www.ready.gov/sites/default/files/2025-04/step_fires_instructor-guide.pdf", "SmallRF"),
          P("American Red Cross: https://www.redcross.org/take-a-class/resources/articles/the-three-cs-of-first-aid-check-call-care", "SmallRF"),
          P("American Red Cross electrical safety: https://www.redcross.org/local/florida/south-florida/about-us/news-and-events/news/fire-prevention-week-20-ways-help-you-prevent-home-fire-south-fl.html", "SmallRF"),
          PageBreak()]

story += [P("05  /  RESILIENCE", "KickerRF"), P("Designed for stress and uncertainty", "HeadRF"),
          P("A panicked caller may tap the wrong option, type only a few words, or lose data connectivity. ReliefFlow addresses these as separate problems, with explicit limits instead of assuming that a text model understands every emergency."),
          P("Fast input with a human fallback", "SubRF"),
          P("Six visible one-tap examples remove the need to compose a complete sentence. An optional keyword box recognizes a small English/Vietnamese vocabulary, but returns only a suggestion. The caller must confirm the proposed scene. If the text contains common negation, several hazards, or no clear match, no status change is sent. The caller can select 'I am not sure what changed', which flags the operations desk for human follow-up. The demo keeps a per-browser event history; production needs an authenticated, durable audit trail and a way to correct mistaken updates."),
          P("Connectivity: three distinct cases", "SubRF")]

channels = Table([[P("CONDITION", "CellWhiteRF"), P("PRACTICAL PATH", "CellWhiteRF")],
                  [P("Wi-Fi/mobile data works", "CellRF"), P("Current prototype: web updates reach its Flask server. The live demo does not reach responders.", "CellRF")],
                  [P("Data lost; cellular voice works", "CellRF"), P("Future option: a normal phone call to a partner-operated voice bridge; transcription may suggest a case, with human dispatcher control. Not built in this prototype.", "CellRF")],
                  [P("No cellular signal", "CellRF"), P("A call cannot reach the bridge. A future offline client may show cached general guidance, but must mark updates unsent until a connection is restored.", "CellRF")]],
                 colWidths=[51*mm,111*mm])
channels.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),INK),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,PALE]),
                              ("VALIGN",(0,0),(-1,-1),"TOP"),("TOPPADDING",(0,0),(-1,-1),10),
                              ("BOTTOMPADDING",(0,0),(-1,-1),10)]))
story += [channels, Spacer(1, 7*mm), P("Validation before any live use", "SubRF"),
          P("Local emergency services would need to approve wording, languages, escalation rules, telephone integration and what happens when a call drops. We would test false keyword matches, negations, missed hazards, one-tap errors, accessibility and network failure. The interface must never imply that a report was delivered or a crew dispatched without positive confirmation from the connected agency."),
          P("FEMA emergency communications: https://www.ready.gov/sites/default/files/2020-08/cert_emergencycommunications_pm_100615.pdf", "SmallRF")]


def page_canvas(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setStrokeColor(LIGHT)
    canvas.line(24*mm, 17*mm, width-24*mm, 17*mm)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(GRAY)
    canvas.drawString(24*mm, 12*mm, "LITTLE BOY'Z RELIEFFLOW  /  STUDENT PROTOTYPE")
    canvas.drawRightString(width-24*mm, 12*mm, f"{doc.page:02d}")
    canvas.restoreState()


doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=24*mm, rightMargin=24*mm,
                        topMargin=23*mm, bottomMargin=25*mm, title="Little Boy'z ReliefFlow - Solution Report",
                        author="Little Boy'z Team")
doc.build(story, onFirstPage=page_canvas, onLaterPages=page_canvas)
print(OUT.resolve())
