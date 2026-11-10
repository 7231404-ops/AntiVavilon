import tempfile
import unittest
from pathlib import Path
from a18_interface import Action, Bridge, Executor, Store

class FakeExecutor(Executor):
    def __init__(self): self.calls=[]
    def execute(self, action: Action):
        self.calls.append(action.kind)
        return f"executed:{action.kind}", 0, f"stdout:{action.kind}", ""

class InterfaceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.db=Path(self.tmp.name)/"mustang_depot.db"; self.store=Store(self.db); self.executor=FakeExecutor(); self.bridge=Bridge(self.store,self.executor)
    def tearDown(self): self.tmp.cleanup()
    def test_migration_and_defaults(self):
        self.assertEqual(self.store.setting("mode"),"manual"); self.assertEqual(self.store.setting("kill_switch"),"0"); self.assertTrue(self.bridge.health()["ok"])
    def test_manual_requires_approval(self):
        a=self.bridge.propose("core_status", request_id="req-test-001"); self.assertEqual(a.status,"pending"); self.assertEqual(a.request_id,"req-test-001"); self.assertEqual(self.executor.calls,[]); a=self.bridge.approve(a.id); self.assertEqual(a.status,"done"); self.assertEqual(self.executor.calls,["core_status"]); self.assertTrue(a.stdout_sha256); self.assertEqual(a.verification,"VERIFIED"); self.assertIsNotNone(a.evidence_id)
        evidence=self.store.list_evidence(a.id); self.assertEqual(len(evidence),1); self.assertEqual(evidence[0]["verdict"],"VERIFIED")
    def test_auto_safe_runs_only_read_checks(self):
        self.store.set_setting("mode","auto_safe"); safe=self.bridge.propose("core_health"); self.assertEqual(safe.status,"done"); unsafe=self.bridge.propose("open_url","https://a18.systems"); self.assertEqual(unsafe.status,"pending")
    def test_kill_switch_blocks_execution(self):
        a=self.bridge.propose("core_status"); self.store.set_setting("kill_switch","1");
        with self.assertRaisesRegex(RuntimeError,"kill switch"): self.bridge.approve(a.id)
        self.assertEqual(self.store.get_action(a.id).status,"pending")
    def test_unknown_action_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"forbidden"): self.bridge.propose("delete_everything","/")
    def test_action_cannot_run_twice(self):
        a=self.bridge.propose("core_status"); self.bridge.approve(a.id)
        with self.assertRaisesRegex(ValueError,"current=done"): self.bridge.approve(a.id)
    def test_atomic_approval_race(self):
        a=self.bridge.propose("core_health"); first=self.store.approve_atomically(a.id)
        self.assertEqual(first.status,"approved")
        with self.assertRaisesRegex(ValueError,"current=approved"): self.store.approve_atomically(a.id)
    def test_migration_preserves_existing_schema(self):
        conn=self.store.connect(); self.assertIn("exit_code", {r[1] for r in conn.execute("PRAGMA table_info(interface_actions)")}); self.assertIn("verification", {r[1] for r in conn.execute("PRAGMA table_info(interface_actions)")}); self.assertTrue(conn.execute("SELECT name FROM sqlite_master WHERE name='interface_evidence'").fetchone()); self.assertTrue(conn.execute("SELECT name FROM sqlite_master WHERE name='interface_policy_decisions'").fetchone()); conn.close()
    def test_policy_decision_is_recorded(self):
        self.bridge.propose("open_url", "https://example.com", request_id="req-policy-1")
        conn=self.store.connect(); row=conn.execute("SELECT verdict,policy,request_id FROM interface_policy_decisions WHERE request_id=?", ("req-policy-1",)).fetchone(); conn.close()
        self.assertEqual(tuple(row), ("ALLOW","HUMAN_APPROVAL","req-policy-1"))

if __name__ == "__main__": unittest.main()
