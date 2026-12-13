"""Deterministic, source-backed waiting guidance for a fictional fire incident.

This is a hackathon simulation. It cannot contact emergency services, assess a
real scene, or replace instructions from a dispatcher or responder.
"""

from copy import deepcopy
import re
import unicodedata

FIRE_SOURCE = "https://www.ready.gov/sites/default/files/2025-04/step_fires_instructor-guide.pdf"
FIRST_AID_SOURCE = "https://www.redcross.org/take-a-class/resources/articles/the-three-cs-of-first-aid-check-call-care"
ELECTRICAL_SOURCE = "https://www.redcross.org/local/florida/south-florida/about-us/news-and-events/news/fire-prevention-week-20-ways-help-you-prevent-home-fire-south-fl.html"

SCENES = {
    "initial": {
        "label": "Fire reported",
        "priority": "high",
        "headline": "A caller reports smoke in a building",
        "description": "Person A has called for help. The caller can still use a clear exit in this fictional scenario.",
        "steps": [
            ("call", "Call the local fire emergency number. Give the exact address and follow the dispatcher.", FIRE_SOURCE),
            ("leave", "If a route is clear, leave the building immediately. Warn others only if it is safe.", FIRE_SOURCE),
            ("smoke", "If you encounter smoke, stay low and use a different safe exit if needed. Do not open a hot door.", FIRE_SOURCE),
            ("outside", "Once outside, stay outside. Do not go back into the building.", FIRE_SOURCE),
        ],
    },
    "fire_spreading": {
        "label": "Fire or smoke is spreading",
        "priority": "critical",
        "headline": "Fire or smoke is spreading",
        "description": "The caller reports a worsening fire scene; the operations desk must review this update.",
        "steps": [
            ("leave", "If a safe exit is available, leave immediately. Do not stop for belongings.", FIRE_SOURCE),
            ("call", "Call the local fire emergency number from a safe place. Give your exact location and follow the dispatcher.", FIRE_SOURCE),
            ("outside", "Stay outside. Do not re-enter the building.", FIRE_SOURCE),
        ],
    },
    "exit_blocked": {
        "label": "Exit blocked by smoke",
        "priority": "critical",
        "headline": "The caller can no longer use the exit",
        "description": "This change requires immediate attention from the dispatcher and the operations desk.",
        "steps": [
            ("call", "Tell the emergency dispatcher that the exit is blocked. Give your exact room or floor and follow their instructions.", FIRE_SOURCE),
            ("other_exit", "Use another exit only if it is clear and safe. Do not open a hot door.", FIRE_SOURCE),
            ("separate", "If you cannot get out, close doors between you and the fire if possible and move to a window to signal for help.", FIRE_SOURCE),
            ("smoke", "Keep low if there is smoke. Do not go back toward the fire to collect belongings.", FIRE_SOURCE),
        ],
    },
    "injury": {
        "label": "Injury reported",
        "priority": "critical",
        "headline": "Someone is injured during the wait",
        "description": "The caller should tell the dispatcher; any care depends on scene safety and training.",
        "steps": [
            ("call", "Tell the emergency dispatcher about the injury, exact location and any change in breathing or responsiveness.", FIRST_AID_SOURCE),
            ("safe", "Keep yourself safe. Do not re-enter a burning building to reach someone.", FIRE_SOURCE),
            ("care", "If the scene is safe, follow the dispatcher's first-aid instructions and give only care you are trained to provide.", FIRST_AID_SOURCE),
            ("outside", "If you are outside, stay outside and direct responders to the reported location.", FIRE_SOURCE),
        ],
    },
    "electrical_hazard": {
        "label": "Electrical sparks or blast",
        "priority": "critical",
        "headline": "Possible electrical hazard reported",
        "description": "Sparks, damaged wiring or an electrical blast may create a fire or shock hazard.",
        "steps": [
            ("move", "Move away from damaged electrical equipment. If there is smoke or fire, leave by a safe route.", ELECTRICAL_SOURCE),
            ("call", "From a safe location, call the local emergency number. Report the electrical hazard and exact address.", ELECTRICAL_SOURCE),
            ("avoid", "Do not touch damaged wires or equipment, especially near water. Do not restore power yourself.", ELECTRICAL_SOURCE),
            ("outside", "Stay outside and follow the dispatcher and responders. Do not re-enter until authorities say it is safe.", FIRE_SOURCE),
        ],
    },
    "uncertain": {
        "label": "I am not sure what changed",
        "priority": "critical",
        "headline": "Unclear new information needs a person",
        "description": "The report is deliberately left unclassified for human follow-up.",
        "steps": [
            ("call", "Tell the emergency dispatcher what you can observe and your exact location. Say when you are unsure.", FIRE_SOURCE),
            ("safe", "If it is safe to leave, move away from the fire and stay outside.", FIRE_SOURCE),
            ("follow", "Follow the dispatcher's instructions. Do not guess about hazards you cannot see.", FIRE_SOURCE),
        ],
    },
    "outside_safe": {
        "label": "Caller safely outside",
        "priority": "monitor",
        "headline": "The caller reports being outside",
        "description": "The fire response may still be needed; this only describes the caller's reported position.",
        "steps": [
            ("call", "Update the emergency dispatcher with your current location and who may still be inside.", FIRE_SOURCE),
            ("stay", "Stay outside and away from the building. Do not go back in for people or belongings.", FIRE_SOURCE),
            ("meet", "Follow responders' directions when they arrive and share any new information.", FIRE_SOURCE),
        ],
    },
}

UPDATE_OPTIONS = {key: value["label"] for key, value in SCENES.items() if key != "initial"}

KEYWORDS = {
    "exit_blocked": [r"\b(exit.{0,12}block|door.{0,12}block|cannot leave|can't leave|trapped|loi ra.{0,12}chan|khong thoat|ket trong)\b"],
    "electrical_hazard": [r"\b(electrical?|sparks?|short circuit|chap dien|no dien|tia lua|day dien)\b"],
    "injury": [r"\b(injur\w*|hurt|bleed\w*|bi thuong|chay mau)\b"],
    "outside_safe": [r"\b(outside|escaped|da ra ngoai|ngoai an toan)\b"],
    "fire_spreading": [r"\b(fire|flames?|smoke|chay|khoi)\b"],
}
NEGATED = re.compile(r"\b(no smoke|no fire|not injured|khong co khoi|khong chay|khong bi thuong)\b")


def suggest_scene(text):
    """Suggest only; never change incident state from keyword text alone."""
    if not isinstance(text, str) or not 2 <= len(text.strip()) <= 160:
        raise ValueError("Enter 2-160 characters or choose a one-tap update.")
    plain = "".join(char for char in unicodedata.normalize("NFD", text.lower())
                    if unicodedata.category(char) != "Mn").replace("đ", "d")
    if NEGATED.search(plain):
        return {"scene": None, "message": "Negation detected. Choose a clear button or ask the dispatcher; no automatic update was sent."}
    matches = [scene for scene, patterns in KEYWORDS.items()
               if any(re.search(pattern, plain) for pattern in patterns)]
    if len(matches) != 1:
        return {"scene": None, "message": "No single clear match. Choose a button or use 'I am not sure'; no automatic update was sent."}
    scene = matches[0]
    return {"scene": scene, "label": SCENES[scene]["label"],
            "message": "Keyword hint only. Confirm the suggested situation before sending an update."}


def fresh_incident():
    return {
        "id": "F01",
        "caller": "Person A (fictional)",
        "location": "Riverside · Building 4 (fictional)",
        "agency": "Fire & rescue",
        "scene": "initial",
        "completed": [],
        "events": [{"index": 1, "label": "Initial fire report", "scene": "initial"}],
        "needs_operator_review": False,
    }


incident = fresh_incident()


def incident_view(current=None):
    current = incident if current is None else current
    scene = SCENES[current["scene"]]
    return {
        **deepcopy(current),
        "priority": scene["priority"],
        "headline": scene["headline"],
        "description": scene["description"],
        "steps": [
            {"id": step_id, "text": label, "source": source,
            "done": step_id in current["completed"]}
            for step_id, label, source in scene["steps"]
        ],
        "update_options": UPDATE_OPTIONS,
        "synthetic": True,
    }


def set_scene(scene, current=None):
    current = incident if current is None else current
    if scene not in UPDATE_OPTIONS:
        raise ValueError("Choose a listed scenario update.")
    current["scene"] = scene
    current["completed"] = []
    current["needs_operator_review"] = True
    next_index = current["events"][-1]["index"] + 1
    current["events"].append({"index": next_index,
                               "label": UPDATE_OPTIONS[scene], "scene": scene})
    current["events"] = current["events"][-12:]
    return incident_view(current)


def complete_step(step_id, done, current=None):
    current = incident if current is None else current
    if step_id not in {item[0] for item in SCENES[current["scene"]]["steps"]}:
        raise ValueError("Unknown checklist step for the current scene.")
    completed = set(current["completed"])
    if done:
        completed.add(step_id)
    else:
        completed.discard(step_id)
    current["completed"] = sorted(completed)
    return incident_view(current)


def acknowledge(current=None):
    current = incident if current is None else current
    current["needs_operator_review"] = False
    return incident_view(current)


def reset(current=None):
    current = incident if current is None else current
    current.clear()
    current.update(fresh_incident())
    return incident_view(current)
