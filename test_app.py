import unittest

import app


class ReliefFlowTests(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()
        app.bridge.reset()

    def test_baseline_and_model_are_compared_under_same_constraints(self):
        response = self.client.get("/api/state")
        self.assertEqual(response.status_code, 200)
        state = response.get_json()
        self.assertTrue(state["synthetic"])
        plan = state["plan"]
        self.assertGreater(plan["metrics"]["high_priority"], plan["baseline_metrics"]["high_priority"])
        self.assertEqual(len({a["team"] for a in plan["assignments"]}), len(plan["assignments"]))
        self.assertEqual(len({a["report"] for a in plan["assignments"]}), len(plan["assignments"]))

    def test_duplicate_is_flagged_and_not_double_dispatched(self):
        state = self.client.get("/api/state").get_json()
        duplicate = next(r for r in state["reports"] if r["id"] == "R02")
        self.assertEqual(duplicate["duplicate_of"], "R01")
        self.assertFalse(any(a["report"] == "R02" for a in state["plan"]["assignments"]))

    def test_road_closure_changes_shortest_route(self):
        before = self.client.get("/api/state").get_json()
        response = self.client.post("/api/roads", json={"a": "Hillview", "b": "Riverside"})
        self.assertEqual(response.status_code, 200)
        after = self.client.get("/api/state").get_json()
        road = lambda state: next(r for r in state["roads"] if {r["a"], r["b"]} == {"Hillview", "Riverside"})
        self.assertFalse(road(before)["closed"])
        self.assertTrue(road(after)["closed"])

    def test_human_can_correct_and_approve_uncertain_report(self):
        response = self.client.post("/api/reports", json={"text": "Something bad is happening near the school.", "sector": "Central", "people": 3})
        self.assertEqual(response.status_code, 201)
        report = response.get_json()["report"]
        self.assertTrue(report["review"])
        reviewed = self.client.post(f"/api/reports/{report['id']}/review", json={"category": "shelter", "confirmed_unique": True})
        self.assertEqual(reviewed.status_code, 200)
        self.assertFalse(reviewed.get_json()["report"]["review"])
        self.assertEqual(reviewed.get_json()["report"]["category"], "shelter")
        state = self.client.get("/api/state").get_json()
        self.assertEqual(next(r for r in state["reports"] if r["id"] == report["id"])["category"], "shelter")

    def test_demo_changes_survive_requests_and_stay_in_one_browser(self):
        self.client.post("/api/incident/update", json={"scene": "electrical_hazard"})
        self.client.post("/api/incident/step", json={"step": "move", "done": True})
        resumed = self.client.get("/api/state").get_json()["incident"]
        self.assertEqual(resumed["scene"], "electrical_hazard")
        self.assertTrue(next(s for s in resumed["steps"] if s["id"] == "move")["done"])
        separate = app.app.test_client().get("/api/state").get_json()["incident"]
        self.assertEqual(separate["scene"], "initial")

    def test_waiting_guidance_changes_with_scene_and_flags_operator(self):
        initial = self.client.get("/api/state").get_json()["incident"]
        self.assertEqual(initial["priority"], "high")
        self.assertFalse(initial["needs_operator_review"])
        self.assertIn("emergency number", initial["steps"][0]["text"])
        updated = self.client.post("/api/incident/update", json={"scene": "exit_blocked"})
        self.assertEqual(updated.status_code, 200)
        incident = updated.get_json()["incident"]
        self.assertEqual(incident["priority"], "critical")
        self.assertTrue(incident["needs_operator_review"])
        self.assertIn("exact room", incident["steps"][0]["text"])
        self.assertEqual(len(incident["events"]), 2)
        acknowledged = self.client.post("/api/incident/acknowledge").get_json()["incident"]
        self.assertFalse(acknowledged["needs_operator_review"])

    def test_waiting_step_and_scenario_validation(self):
        self.assertEqual(self.client.post("/api/incident/update", json={"scene": "unknown"}).status_code, 400)
        self.assertEqual(self.client.post("/api/incident/step", json={"step": "call", "done": "yes"}).status_code, 400)
        completed = self.client.post("/api/incident/step", json={"step": "call", "done": True}).get_json()["incident"]
        self.assertTrue(completed["steps"][0]["done"])
        updated = self.client.post("/api/incident/update", json={"scene": "outside_safe"}).get_json()["incident"]
        self.assertFalse(updated["steps"][0]["done"])
        self.assertEqual(self.client.post("/api/incident/step", json={"step": "leave", "done": True}).status_code, 400)

    def test_keyword_hint_requires_confirmation_and_handles_ambiguity(self):
        hint = self.client.post("/api/incident/suggest", json={"text": "electrical sparks"}).get_json()["suggestion"]
        self.assertEqual(hint["scene"], "electrical_hazard")
        self.assertEqual(self.client.get("/api/state").get_json()["incident"]["scene"], "initial")
        negated = self.client.post("/api/incident/suggest", json={"text": "no smoke"}).get_json()["suggestion"]
        self.assertIsNone(negated["scene"])
        mixed = self.client.post("/api/incident/suggest", json={"text": "smoke and injury"}).get_json()["suggestion"]
        self.assertIsNone(mixed["scene"])

    def test_one_tap_electrical_update_has_safe_steps_and_review_flag(self):
        response = self.client.post("/api/incident/update", json={"scene": "electrical_hazard"})
        self.assertEqual(response.status_code, 200)
        incident = response.get_json()["incident"]
        self.assertEqual(incident["priority"], "critical")
        self.assertTrue(incident["needs_operator_review"])
        self.assertIn("Do not touch", " ".join(step["text"] for step in incident["steps"]))
        self.assertTrue(all(step["source"].startswith("https://") for step in incident["steps"]))


if __name__ == "__main__":
    unittest.main()
