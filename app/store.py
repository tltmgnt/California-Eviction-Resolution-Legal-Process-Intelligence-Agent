"""SQLite persistence with append-only case events."""
import json, os, sqlite3, uuid
from datetime import datetime, timezone
from pathlib import Path
DB_PATH = os.getenv("DATABASE_PATH", "./data/cases.db")
def now(): return datetime.now(timezone.utc).isoformat()
def connect():
 path=Path(DB_PATH); path.parent.mkdir(parents=True,exist_ok=True)
 db=sqlite3.connect(path); db.row_factory=sqlite3.Row; db.execute("PRAGMA foreign_keys=ON"); return db
def init_db():
 with connect() as db:
  db.executescript("""
  CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY,party_role TEXT NOT NULL,property_address TEXT NOT NULL,county TEXT NOT NULL,city TEXT,case_stage TEXT NOT NULL,contact_name TEXT,created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS answers(id TEXT PRIMARY KEY,case_id TEXT NOT NULL REFERENCES cases(id),question_id TEXT NOT NULL,answer TEXT NOT NULL,created_at TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS evidence(id TEXT PRIMARY KEY,case_id TEXT NOT NULL REFERENCES cases(id),kind TEXT NOT NULL,title TEXT NOT NULL,source_date TEXT,description TEXT,document_text TEXT,verification_status TEXT NOT NULL,created_at TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS case_events(sequence INTEGER PRIMARY KEY AUTOINCREMENT,id TEXT UNIQUE NOT NULL,case_id TEXT NOT NULL REFERENCES cases(id),event_type TEXT NOT NULL,payload_json TEXT NOT NULL,occurred_at TEXT NOT NULL);
  CREATE TRIGGER IF NOT EXISTS events_no_update BEFORE UPDATE ON case_events BEGIN SELECT RAISE(ABORT,'case_events is append-only'); END;
  CREATE TRIGGER IF NOT EXISTS events_no_delete BEFORE DELETE ON case_events BEGIN SELECT RAISE(ABORT,'case_events is append-only'); END;
  """)
def add_event(db,cid,kind,payload):
 db.execute("INSERT INTO case_events VALUES(NULL,?,?,?,?,?)",(str(uuid.uuid4()),cid,kind,json.dumps(payload,sort_keys=True),now()))
def create_case(d):
 cid=str(uuid.uuid4()); stamp=now()
 with connect() as db:
  db.execute("INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?)",(cid,d["party_role"],d["property_address"],d["county"],d.get("city"),d["case_stage"],d.get("contact_name"),stamp,stamp))
  add_event(db,cid,"CASE_CREATED",{"role":d["party_role"],"county":d["county"],"city":d.get("city")})
 return get_case(cid)
def get_case(cid):
 with connect() as db:
  row=db.execute("SELECT * FROM cases WHERE id=?",(cid,)).fetchone()
  if not row:return None
  d=dict(row)
  for key,sql in [("answers","SELECT * FROM answers WHERE case_id=? ORDER BY created_at"),("evidence","SELECT * FROM evidence WHERE case_id=? ORDER BY created_at"),("events","SELECT * FROM case_events WHERE case_id=? ORDER BY sequence")]:
   d[key]=[dict(x) for x in db.execute(sql,(cid,))]
  return d
def list_cases():
 with connect() as db:return [dict(x) for x in db.execute("SELECT * FROM cases ORDER BY created_at DESC")]
def add_answer(cid,qid,answer):
 aid=str(uuid.uuid4()); stamp=now()
 with connect() as db:
  db.execute("INSERT INTO answers VALUES(?,?,?,?,?)",(aid,cid,qid,answer,stamp)); add_event(db,cid,"ANSWER_RECORDED",{"question_id":qid,"answer_id":aid}); db.execute("UPDATE cases SET updated_at=? WHERE id=?",(stamp,cid))
 return {"id":aid,"question_id":qid,"answer":answer,"created_at":stamp}
def add_evidence(cid,d):
 eid=str(uuid.uuid4()); stamp=now()
 with connect() as db:
  db.execute("INSERT INTO evidence VALUES(?,?,?,?,?,?,?,?,?)",(eid,cid,d["kind"],d["title"],d.get("source_date"),d.get("description"),d.get("document_text"),d["verification_status"],stamp))
  add_event(db,cid,"EVIDENCE_REGISTERED",{"evidence_id":eid,"kind":d["kind"],"title":d["title"]})
 return {"id":eid,**d,"created_at":stamp}
def add_custom_event(cid,kind,payload):
 with connect() as db:add_event(db,cid,kind,payload)
