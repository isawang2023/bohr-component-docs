"""Synthetic negative cases; never certify actual product or Figma truth."""
import copy
import unittest
import test_check_evidence as fixtures
import test_business_evidence as business_fixtures


def document_fixture(t, mode="design"):
    t.contract.update(task_mode=mode, request_basis={"text": "synthetic request", "locator": "synthetic://request", "requested_mode": mode}, deliverables=["component-documentation"])
    t.contract["document_roots"] = {}
    for role, groups in (("assets", ("A", "C")), ("rules", ("A", "B")), ("examples", ("A", "B", "C")), ("components", ("A", "C"))):
        location = {"file_key": "synthetic-file", "node_id": role}
        ids = []
        for group in groups:
            c = copy.deepcopy(next(x for x in t.contract["checks"] if x["group"] == group))
            c.update(id=role+"-"+group, document_role=role)
            row = copy.deepcopy(next(x for x in t.report["checks"] if x["id"] == group))
            row.update(id=c["id"], target_root=dict(location))
            t.contract["checks"].append(c); t.report["checks"].append(row); ids.append(c["id"])
        t.contract["document_roots"][role] = dict(location, checks=ids)


def add_two_platform_scenarios(t):
    t.contract["deliverables"] = ["component-documentation", "business-cases"]
    t.contract["business_scenarios"] = []
    for platform, source in (("Web", "D"), ("Desktop", "D-desktop")):
        t.contract["business_scenarios"].append({"id": "synthetic-"+platform, "platform": platform,
            "task": "synthetic operation", "source_check": source, "composition_check": "C",
            "elements": [{"id": "input", "source": "synthetic input", "check": "A"},
                         {"id": "submit", "source": "synthetic submit", "check": "B"}],
            "relations": [{"from": "input", "to": "submit", "check": "C"}]})


class PackageContractTests(unittest.TestCase):
    run_check = fixtures.EvidenceTests.run_check
    def setUp(self):
        fixtures.EvidenceTests.setUp(self)
        document_fixture(self)

    def test_design_with_four_separate_roots_passes(self):
        self.assertEqual({"assets", "rules", "examples", "components"}, set(self.contract["document_roots"]))
        self.assertEqual([], self.run_check()["errors"])

    def test_assets_omitted_is_rejected(self):
        del self.contract["document_roots"]["assets"]
        self.assertTrue(self.run_check()["errors"])

    def test_document_roots_reuse_checks_is_rejected(self):
        self.contract["document_roots"]["examples"]["checks"] = self.contract["document_roots"]["rules"]["checks"]
        self.assertTrue(self.run_check()["errors"])

    def test_check_target_root_mismatch_is_rejected(self):
        next(x for x in self.report["checks"] if x["id"] == "rules-A")["target_root"]["node_id"] = "wrong"
        self.assertTrue(self.run_check()["errors"])

    def test_full_task_deleted_deliverables_is_rejected(self):
        self.contract["task_mode"] = self.contract["request_basis"]["requested_mode"] = "full"
        self.contract.pop("deliverables"); self.contract.pop("document_roots")
        self.assertTrue(self.run_check()["errors"])

    def test_full_task_exempting_both_platforms_is_rejected(self):
        self.contract["task_mode"] = self.contract["request_basis"]["requested_mode"] = "full"
        add_two_platform_scenarios(self)
        for c in self.contract["checks"]:
            if c["group"] == "D":
                c.update(applicable=False, reason="self-excluded")
                next(x for x in self.report["checks"] if x["id"] == c["id"])["status"] = "不适用"
        self.assertTrue(any("不得改为不适用" in e for e in self.run_check()["errors"]))

    def test_full_mode_downgraded_without_user_change_is_rejected(self):
        self.contract["request_basis"]["requested_mode"] = "full"
        self.assertTrue(self.run_check()["errors"])

    def test_scope_change_requires_traceable_user_record(self):
        self.contract["request_basis"]["requested_mode"] = "full"
        self.contract["scope_change"] = {"to": "design", "reason": "too hard"}
        self.assertTrue(self.run_check()["errors"])

    def test_explicit_scope_change_can_pass(self):
        self.contract["request_basis"]["requested_mode"] = "full"
        self.contract["scope_change"] = {"from": "full", "to": "design", "text": "synthetic explicit user instruction", "locator": "synthetic://new-request", "approved_by": "synthetic-user", "date": "2026-12-02"}
        self.assertEqual([], self.run_check()["errors"])

    def test_valid_full_mode_cannot_omit_business_declaration(self):
        self.contract["task_mode"] = self.contract["request_basis"]["requested_mode"] = "full"
        add_two_platform_scenarios(self)
        self.contract["deliverables"].remove("business-cases")
        self.assertTrue(any("不得省略business-cases" in e for e in self.run_check()["errors"]))

    def test_assets_cannot_alias_rules_location(self):
        self.contract["document_roots"]["assets"]["node_id"] = "rules"
        self.assertTrue(self.run_check()["errors"])

    def test_missing_mode_or_request_is_rejected(self):
        self.contract.pop("task_mode");self.contract.pop("request_basis")
        self.assertTrue(self.run_check()["errors"])


class ScenarioPlatformTests(unittest.TestCase):
    run_check = fixtures.EvidenceTests.run_check
    def setUp(self):
        business_fixtures.BusinessEvidenceTests.setUp(self)
        self.contract.update(task_mode="local", request_basis={"text": "synthetic business task", "locator": "synthetic://request", "requested_mode": "local"})

    def test_desktop_using_web_source_is_rejected(self):
        self.contract["business_scenarios"][0]["platform"] = "Desktop"
        self.assertTrue(self.run_check()["errors"])

    def test_invalid_scenario_platform_is_rejected(self):
        self.contract["business_scenarios"][0]["platform"] = "Anything"
        self.assertTrue(self.run_check()["errors"])

    def test_full_task_web_only_scenario_is_rejected(self):
        document_fixture(self, "full")
        self.contract["deliverables"].append("business-cases")
        self.assertTrue(self.run_check()["errors"])

    def test_full_task_independent_platform_scenarios_pass(self):
        document_fixture(self, "full")
        self.contract["deliverables"].append("business-cases")
        other = copy.deepcopy(self.contract["business_scenarios"][0])
        other.update(id="feedback-desktop",platform="Desktop",source_check="D-desktop")
        self.contract["business_scenarios"].append(other)
        self.assertEqual([],self.run_check()["errors"])
