"""Little Boy'z ReliefFlow: transparent disaster-response triage and dispatch demo.

All reports, places, roads and teams in this prototype are synthetic.
No dispatch is sent to a real emergency service.
"""

from __future__ import annotations

from itertools import product
from copy import deepcopy
import math
import os

from flask import Flask, has_request_context, jsonify, render_template, request, session
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import make_pipeline

import bridge

app = Flask(__name__)
# This prototype stores only fictional demo changes in a signed browser cookie.
# A stable key lets independent Vercel functions read the same cookie.
app.secret_key = os.environ.get("RELIEFFLOW_SESSION_SECRET", "reliefflow-fictional-demo-v1")

CATEGORIES = {
    "medical": "Medical",
    "evacuation": "Evacuation",
    "water": "Clean water",
    "food": "Food",
    "shelter": "Shelter",
}

# Curated examples created for this prototype; they are not a real crisis dataset.
TRAINING = {
    "medical": [
        "Injured people need a doctor and first aid urgently",
        "Our child has a fever and requires medicine",
        "We need an ambulance for an elderly patient",
        "A woman is bleeding and needs medical help",
        "Several people have wounds and need bandages",
        "A diabetic person has no insulin or medicine",
        "Sick residents need a clinic and a nurse",
        "Someone is unconscious and needs urgent care",
        "We need medical supplies for injured residents",
        "A pregnant woman needs a doctor today",
    ],
    "evacuation": [
        "Families are trapped by floodwater and need evacuation",
        "Water is rising and we must get out now",
        "People are stranded on a roof and need a rescue boat",
        "The bridge is blocked and residents cannot leave",
        "Our home is flooding please rescue us",
        "Children are stuck across the river and need transport",
        "We need help moving residents to safety",
        "Several households cannot escape the flooded street",
        "Evacuate the village before the water rises",
        "A rescue team is needed for trapped people",
    ],
    "water": [
        "Families need clean drinking water",
        "Our tap water is contaminated and unsafe",
        "Please deliver bottled water to households",
        "We have no safe water for drinking",
        "The water supply is broken and we need water",
        "Children need clean water at the school",
        "The well is dirty and residents need drinking water",
        "Deliver water containers to the shelter",
        "We have run out of drinking water",
        "Safe potable water is urgently needed",
    ],
    "food": [
        "Families need food and meals today",
        "We have no rice or groceries left",
        "Please deliver food packs for residents",
        "Children have no meals and need food",
        "We need bread and dry rations",
        "The community kitchen has no food supplies",
        "Households have run out of food",
        "Send emergency meal kits to this neighborhood",
        "People are hungry and need groceries",
        "Food packets are required for displaced families",
    ],
    "shelter": [
        "Families need a safe shelter tonight",
        "Our house is damaged and we need a place to stay",
        "Please provide tents and blankets",
        "Displaced people need temporary housing",
        "The school shelter needs more space",
        "We have no roof and require accommodation",
        "Send blankets and sleeping mats for families",
        "Residents need temporary shelter after the flood",
        "We need tents for displaced households",
        "People require a dry place to sleep tonight",
    ],
}

examples = [(text, label) for label, texts in TRAINING.items() for text in texts]
model = make_pipeline(
    TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True),
    LogisticRegression(max_iter=1000, class_weight="balanced", random_state=7),
)
model.fit([text for text, _ in examples], [label for _, label in examples])

SECTORS = {
    "Northbank": {"x": 23, "y": 18},
    "Hillview": {"x": 52, "y": 12},
    "West End": {"x": 10, "y": 48},
    "Central": {"x": 45, "y": 44},
    "Riverside": {"x": 76, "y": 37},
    "Southgate": {"x": 30, "y": 80},
    "Eastbank": {"x": 79, "y": 77},
}
ROADS = [
    ("Northbank", "Hillview"), ("Northbank", "West End"),
    ("Northbank", "Central"), ("Hillview", "Central"),
    ("Hillview", "Riverside"), ("West End", "Central"),
    ("West End", "Southgate"), ("Central", "Riverside"),
    ("Central", "Southgate"), ("Central", "Eastbank"),
    ("Riverside", "Eastbank"), ("Southgate", "Eastbank"),
]
DEFAULT_CLOSED = [("Central", "Riverside"), ("West End", "Southgate")]
closed_roads = {tuple(sorted(edge)) for edge in DEFAULT_CLOSED}

TEAMS = [
    {"id": "T1", "name": "Rescue One", "base": "Central", "skills": ["evacuation", "medical"], "capacity": 8, "color": "#ef7659"},
    {"id": "T2", "name": "Supply Two", "base": "Southgate", "skills": ["water", "food", "shelter"], "capacity": 12, "color": "#70b3dc"},
    {"id": "T3", "name": "Mobile Three", "base": "Hillview", "skills": list(CATEGORIES), "capacity": 5, "color": "#c3a3f5"},
]

SEED_REPORTS = [
    ("R00", "We need help moving residents to safety next week.", "Central", 2),
    ("R01", "Two families are trapped on a roof. Water rising, rescue needed now.", "Riverside", 6),
    ("R02", "Two families trapped on a roof at Riverside. Water rising; rescue now.", "Riverside", 6),
    ("R03", "Our elderly neighbor is injured and needs a doctor urgently.", "Northbank", 2),
    ("R04", "We have no clean drinking water for 10 residents.", "Eastbank", 10),
    ("R05", "Please send food packs for 8 people today.", "West End", 8),
    ("R06", "Our homes are damaged. Five residents need tents and shelter tonight.", "Southgate", 5),
    ("R07", "A pregnant woman needs medical help now.", "Hillview", 2),
    ("R08", "Water supply is broken; 12 people need bottled water.", "Northbank", 12),
    ("R09", "Three households have no food or groceries.", "Central", 9),
    ("R10", "Residents cannot leave the flooded street; please evacuate.", "Eastbank", 4),
    ("R11", "We need blankets and a dry place to sleep.", "West End", 4),
    ("R12", "Please help, situation at the old building is bad.", "Riverside", 3),
]
reports = [
    {"id": report_id, "text": text, "sector": sector, "people": people, "created": i}
    for i, (report_id, text, sector, people) in enumerate(SEED_REPORTS)
]


def current_reports() -> list[dict]:
    if not has_request_context():
        return reports
    items = deepcopy(reports)
    reviews = session.get("reviews", {})
    for item in items:
        item.update(reviews.get(item["id"], {}))
    return items + session.get("added_reports", [])


def current_closed_roads() -> set[tuple[str, str]]:
    if has_request_context() and "closed_roads" in session:
        return {tuple(edge) for edge in session["closed_roads"]}
    return closed_roads


def current_incident() -> dict:
    return session.get("incident", bridge.fresh_incident())


def analyze_report(report: dict) -> dict:
    probs = model.predict_proba([report["text"]])[0]
    labels = model.classes_
    top = int(probs.argmax())
    category = str(report.get("category_override") or labels[top])
    confidence = round(float(probs[top]), 3)
    text = report["text"].lower()
    urgent = any(word in text for word in ("trapped", "rising", "injured", "pregnant", "unconscious", "bleeding", "now", "urgently", "tonight"))
    severity = 3 if urgent else 2 if report["people"] >= 8 else 1
    # Confidence is a review signal, not a calibrated probability of correctness.
    review = not report.get("approved", False) and (confidence < 0.27 or category == "medical" or "bad" in text)
    return {**report, "category": category, "category_label": CATEGORIES[category],
            "confidence": confidence, "severity": severity, "review": review}


def annotated_reports() -> list[dict]:
    result = [analyze_report(report) for report in current_reports()]
    vectors = model.named_steps["tfidfvectorizer"].transform([r["text"] for r in result])
    sim = cosine_similarity(vectors)
    for i, item in enumerate(result):
        matches = [result[j]["id"] for j in range(i) if result[j]["sector"] == item["sector"]
                   and result[j]["category"] == item["category"] and sim[i, j] >= 0.28]
        item["duplicate_of"] = None if item.get("confirmed_unique") else matches[0] if matches else None
    return result


def edge_weight(a: str, b: str) -> float:
    p, q = SECTORS[a], SECTORS[b]
    return round(math.hypot(p["x"] - q["x"], p["y"] - q["y"]) / 5, 1)


def route(start: str, end: str) -> tuple[float, list[str]]:
    roads_closed = current_closed_roads()
    unvisited = set(SECTORS)
    dist = {node: math.inf for node in SECTORS}
    previous = {}
    dist[start] = 0.0
    while unvisited:
        current = min(unvisited, key=lambda node: dist[node])
        if current == end or math.isinf(dist[current]):
            break
        unvisited.remove(current)
        for a, b in ROADS:
            if tuple(sorted((a, b))) in roads_closed:
                continue
            neighbor = b if a == current else a if b == current else None
            if neighbor in unvisited:
                candidate = dist[current] + edge_weight(current, neighbor)
                if candidate < dist[neighbor]:
                    dist[neighbor] = candidate
                    previous[neighbor] = current
    if math.isinf(dist[end]):
        return math.inf, []
    path = [end]
    while path[-1] != start:
        path.append(previous[path[-1]])
    return round(dist[end], 1), list(reversed(path))


def eligible(team: dict, report: dict) -> bool:
    return report["category"] in team["skills"] and report["people"] <= team["capacity"]


def plan() -> dict:
    items = [r for r in annotated_reports() if not r["duplicate_of"] and not r["review"]]
    candidates = {team["id"]: [] for team in TEAMS}
    for team in TEAMS:
        for report in items:
            minutes, path = route(team["base"], report["sector"])
            if eligible(team, report) and not math.isinf(minutes):
                # Priority rewards severe needs; travel cost favours prompt response.
                priority = report["severity"] * 12 + min(report["people"], 8) * 0.7
                score = round(priority - minutes * 0.85, 1)
                candidates[team["id"]].append({"team": team["id"], "report": report["id"],
                                                "minutes": minutes, "path": path, "score": score,
                                                "severity": report["severity"]})
    choices = [[None] + candidates[t["id"]] for t in TEAMS]
    best, best_score = [], -math.inf
    for combination in product(*choices):
        selected = [entry for entry in combination if entry]
        if len({entry["report"] for entry in selected}) != len(selected):
            continue
        score = sum(entry["score"] for entry in selected)
        if score > best_score:
            best, best_score = selected, score
    # First-come-first-served baseline under the same eligibility and road constraints.
    baseline = []
    available = set(t["id"] for t in TEAMS)
    for report in items:
        matches = [entry for entries in candidates.values() for entry in entries
                   if entry["report"] == report["id"] and entry["team"] in available]
        if matches:
            chosen = min(matches, key=lambda entry: entry["minutes"])
            baseline.append(chosen)
            available.remove(chosen["team"])
    def metrics(entries):
        return {"served": len(entries), "high_priority": sum(e["severity"] == 3 for e in entries),
                "travel_minutes": round(sum(e["minutes"] for e in entries), 1),
                "objective": round(sum(e["score"] for e in entries), 1)}
    return {"assignments": best, "baseline": baseline, "metrics": metrics(best),
            "baseline_metrics": metrics(baseline), "awaiting_review": sum(r["review"] for r in annotated_reports()),
            "duplicates": sum(bool(r["duplicate_of"]) for r in annotated_reports())}


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/state")
def state():
    return jsonify({"reports": annotated_reports(), "teams": TEAMS, "sectors": SECTORS,
                    "roads": [{"a": a, "b": b, "closed": tuple(sorted((a, b))) in current_closed_roads()}
                              for a, b in ROADS], "plan": plan(), "incident": bridge.incident_view(current_incident()),
                    "synthetic": True})


@app.post("/api/incident/update")
def update_incident():
    data = request.get_json(silent=True) or {}
    try:
        current = current_incident()
        result = bridge.set_scene(data.get("scene"), current)
        session["incident"] = current
        return jsonify({"incident": result})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.post("/api/incident/suggest")
def suggest_incident():
    data = request.get_json(silent=True) or {}
    try:
        return jsonify({"suggestion": bridge.suggest_scene(data.get("text"))})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.post("/api/incident/step")
def update_incident_step():
    data = request.get_json(silent=True) or {}
    if not isinstance(data.get("done"), bool):
        return jsonify({"error": "done must be true or false."}), 400
    try:
        current = current_incident()
        result = bridge.complete_step(data.get("step"), data["done"], current)
        session["incident"] = current
        return jsonify({"incident": result})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.post("/api/incident/acknowledge")
def acknowledge_incident():
    current = current_incident()
    result = bridge.acknowledge(current)
    session["incident"] = current
    return jsonify({"incident": result})


@app.post("/api/incident/reset")
def reset_incident():
    session.pop("incident", None)
    return jsonify({"incident": bridge.incident_view(current_incident())})


@app.post("/api/reports")
def add_report():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    sector = str(data.get("sector", ""))
    try:
        people = int(data.get("people", 1))
    except (TypeError, ValueError):
        return jsonify({"error": "People must be a whole number."}), 400
    if len(text) < 12 or len(text) > 500 or sector not in SECTORS or not 1 <= people <= 100:
        return jsonify({"error": "Enter a report of 12–500 characters, a sector and 1–100 people."}), 400
    items = current_reports()
    added = session.get("added_reports", [])
    if len(added) >= 5:
        return jsonify({"error": "This demo session allows up to five new reports."}), 400
    report = {"id": f"R{max(int(item['id'][1:]) for item in items) + 1:02}", "text": text, "sector": sector,
              "people": people, "created": len(items)}
    session["added_reports"] = added + [report]
    return jsonify({"report": analyze_report(report)}), 201


@app.post("/api/roads")
def toggle_road():
    data = request.get_json(silent=True) or {}
    edge = tuple(sorted((data.get("a"), data.get("b"))))
    if edge not in {tuple(sorted(item)) for item in ROADS}:
        return jsonify({"error": "Unknown road."}), 400
    updated = current_closed_roads()
    if edge in updated:
        updated.remove(edge)
    else:
        updated.add(edge)
    session["closed_roads"] = [list(item) for item in sorted(updated)]
    return jsonify({"closed": edge in updated})


@app.post("/api/reports/<report_id>/review")
def review_report(report_id):
    data = request.get_json(silent=True) or {}
    report = next((item for item in current_reports() if item["id"] == report_id), None)
    if not report:
        return jsonify({"error": "Unknown report."}), 404
    category = data.get("category")
    if category not in CATEGORIES:
        return jsonify({"error": "Choose a valid need category."}), 400
    report["category_override"] = category
    report["approved"] = True
    report["confirmed_unique"] = bool(data.get("confirmed_unique"))
    if report_id in {item["id"] for item in reports}:
        reviews = session.get("reviews", {})
        reviews[report_id] = {key: report[key] for key in ("category_override", "approved", "confirmed_unique")}
        session["reviews"] = reviews
    else:
        session["added_reports"] = [report if item["id"] == report_id else item
                                    for item in session.get("added_reports", [])]
    return jsonify({"report": analyze_report(report)})


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5000)
