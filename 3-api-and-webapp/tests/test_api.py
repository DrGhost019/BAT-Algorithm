"""API integration tests covering all endpoints and validation rules."""

import unittest

from fastapi.testclient import TestClient

from api.main import app


class TestAPI(unittest.TestCase):
    """Verify Section 6 schemas and Section 7 validation rules."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(app)

    def test_get_foods_and_scenarios_and_backup(self) -> None:
        foods_resp = self.client.get("/api/foods")
        self.assertEqual(foods_resp.status_code, 200)
        foods_data = foods_resp.json()
        self.assertEqual(len(foods_data["foods"]), 6)

        scen_resp = self.client.get("/api/scenarios")
        self.assertEqual(scen_resp.status_code, 200)
        self.assertEqual(len(scen_resp.json()), 5)

        backup_resp = self.client.get("/api/backup")
        self.assertEqual(backup_resp.status_code, 200)
        backup = backup_resp.json()
        self.assertIn("ba", backup)
        self.assertIn("lp", backup)
        self.assertIn("gap_percent", backup)

    def test_post_lp_run_compare_and_multi_run(self) -> None:
        lp_resp = self.client.post("/api/lp", json={})
        self.assertEqual(lp_resp.status_code, 200)
        lp = lp_resp.json()
        self.assertEqual(lp["status"], "optimal")
        self.assertAlmostEqual(lp["cost"], 87.2636, delta=0.01)

        run_resp = self.client.post(
            "/api/run",
            json={"config": {"n": 20, "T": 50, "seed": 42}},
        )
        self.assertEqual(run_resp.status_code, 200)
        run_data = run_resp.json()
        self.assertEqual(run_data["n_evals"], 20 + 20 * 50)
        self.assertEqual(len(run_data["history"]["best_cost"]), 50)

        cmp_resp = self.client.post(
            "/api/compare",
            json={"config": {"n": 20, "T": 50, "seed": 42}},
        )
        self.assertEqual(cmp_resp.status_code, 200)
        cmp_data = cmp_resp.json()
        self.assertIn("gap_percent", cmp_data)
        self.assertIn("energy_ok", cmp_data["constraints"])
        self.assertIn("protein_ok", cmp_data["constraints"])

        mr_resp = self.client.post(
            "/api/multi-run",
            json={"config": {"n": 20, "T": 40, "seed": 42}, "runs": 3},
        )
        self.assertEqual(mr_resp.status_code, 200)
        mr_data = mr_resp.json()
        self.assertEqual(mr_data["runs"], 3)
        self.assertEqual(len(mr_data["costs"]), 3)
        self.assertEqual(len(mr_data["mean_history"]), 40)

    def test_dataset_override_with_added_food(self) -> None:
        foods_data = self.client.get("/api/foods").json()
        foods_data["foods"].append(
            {
                "id": "potato",
                "name_fa": "سیب‌زمینی",
                "name_en": "Potato",
                "energy_kcal": 87,
                "protein_g": 1.9,
                "price": 4,
                "min_g": 0,
                "max_g": 400,
            }
        )
        resp = self.client.post(
            "/api/compare",
            json={"config": {"n": 20, "T": 50}, "dataset": foods_data},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json()["lp"]["plan"]), 7)

    def test_all_five_scenarios_via_api(self) -> None:
        base_foods = self.client.get("/api/foods").json()
        scenarios = self.client.get("/api/scenarios").json()
        self.assertEqual(len(scenarios), 5)

        for sc in scenarios:
            import copy

            ds = copy.deepcopy(base_foods)
            overrides = sc.get("dataset_overrides") or {}
            for fid, patch in (overrides.get("food_updates") or {}).items():
                for food in ds["foods"]:
                    if food["id"] == fid:
                        food.update(patch)
            for extra in overrides.get("add_foods") or []:
                ds["foods"].append(extra)

            resp = self.client.post(
                "/api/compare",
                json={"config": sc["config_overrides"], "dataset": ds},
            )
            self.assertEqual(resp.status_code, 200, f"Scenario {sc['id']} failed: {resp.text}")
            data = resp.json()
            if sc["id"] == "tiny_lambda":
                self.assertFalse(data["ba"]["feasible"])
            elif sc["id"] == "new_food":
                self.assertEqual(len(data["ba"]["plan"]), 7)
                self.assertLess(data["lp"]["cost"], 87.2636)
            elif sc["id"] == "price_change":
                rice_lp = next(p["grams"] for p in data["lp"]["plan"] if p["id"] == "rice")
                self.assertLess(rice_lp, 374.0)

    def test_validation_errors(self) -> None:
        bad_payloads = [
            ("/api/run", {"config": {"n": 1}}),
            ("/api/run", {"config": {"T": 0}}),
            ("/api/run", {"config": {"alpha": 1.2}}),
            ("/api/run", {"config": {"gamma": 0.0}}),
            ("/api/run", {"config": {"f_min": 3.0, "f_max": 1.0}}),
            ("/api/multi-run", {"config": {"n": 10, "T": 10}, "runs": 101}),
            ("/api/multi-run", {"config": {"n": 100, "T": 500}, "runs": 50}),
        ]
        for path, payload in bad_payloads:
            resp = self.client.post(path, json=payload)
            self.assertEqual(resp.status_code, 422, f"Expected 422 for {path} with {payload}")
            self.assertIn("detail", resp.json())


if __name__ == "__main__":
    unittest.main()
