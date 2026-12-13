"""Small, independent synthetic check; results are not field validation."""

from sklearn.metrics import accuracy_score, confusion_matrix
import app

CASES = [
    ("A patient is wounded and needs urgent treatment", "medical"),
    ("Please send a nurse for a sick child", "medical"),
    ("An ambulance is required for an injured person", "medical"),
    ("Families are stranded by floodwater and must be rescued", "evacuation"),
    ("Help us escape the rising water", "evacuation"),
    ("Residents are trapped and need a boat", "evacuation"),
    ("We have no drinking water after the pipe broke", "water"),
    ("Bring safe water bottles for the community", "water"),
    ("The well is contaminated; clean water needed", "water"),
    ("Please bring meals to hungry families", "food"),
    ("We need dry rations and rice", "food"),
    ("No groceries remain for the children", "food"),
    ("We need tents because the houses are damaged", "shelter"),
    ("Displaced families require somewhere dry to sleep", "shelter"),
    ("Please send blankets for the temporary camp", "shelter"),
]

if __name__ == "__main__":
    truth = [label for _, label in CASES]
    pred = list(app.model.predict([text for text, _ in CASES]))
    print("Synthetic held-out accuracy:", f"{accuracy_score(truth, pred):.1%}", f"({sum(a == b for a,b in zip(truth,pred))}/{len(CASES)})")
    print("Classes:", list(app.CATEGORIES))
    print(confusion_matrix(truth, pred, labels=list(app.CATEGORIES)))
    for (text, expected), actual in zip(CASES, pred):
        if expected != actual:
            print("Miss:", expected, "->", actual, ":", text)
