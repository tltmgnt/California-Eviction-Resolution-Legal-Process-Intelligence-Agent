import os, tempfile, unittest
from unittest.mock import patch
from app import store
from app.workflow import QUESTION_BANK, readiness, worksheet
class WorkflowTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.patch=patch.object(store,"DB_PATH",os.path.join(self.tmp.name,"case.db"));self.patch.start();store.init_db()
  self.case=store.create_case({"party_role":"tenant","property_address":"10 Main St, Santa Barbara, CA","county":"Santa Barbara","city":"Santa Barbara","case_stage":"notice_received"})
 def tearDown(self):self.patch.stop();self.tmp.cleanup()
 def test_distinct_questionnaires(self):
  self.assertIn("allegations",{q["id"] for q in QUESTION_BANK["tenant"]});self.assertIn("authority",{q["id"] for q in QUESTION_BANK["landlord"]})
 def test_created_event(self):
  self.assertEqual(store.get_case(self.case["id"])["events"][0]["event_type"],"CASE_CREATED")
 def test_readiness_marks_missing_evidence_and_deadline_unverified(self):
  r=readiness(self.case,[],[]);self.assertEqual(r["status"],"INCOMPLETE");self.assertIn("proof_of_service",r["missing_evidence_categories"]);self.assertTrue(r["deadline_status"].startswith("NOT CALCULATED"))
 def test_answers_and_evidence_recorded(self):
  store.add_answer(self.case["id"],"tenancy","Agreement began on a stated date.")
  store.add_evidence(self.case["id"],{"kind":"agreement","title":"Lease","verification_status":"ASSERTED"})
  c=store.get_case(self.case["id"]);self.assertEqual(len(c["answers"]),1);self.assertEqual(len(c["evidence"]),1)
  self.assertEqual([e["event_type"] for e in c["events"]],["CASE_CREATED","ANSWER_RECORDED","EVIDENCE_REGISTERED"])
 def test_event_log_is_append_only(self):
  with store.connect() as db:
   with self.assertRaises(Exception):db.execute("UPDATE case_events SET event_type='ALTERED' WHERE case_id=?",(self.case["id"],))
 def test_worksheet_is_not_filing(self):
  self.assertIn("not a court form",worksheet(self.case,[],[]))
if __name__=="__main__":unittest.main()
