import hmac, os
from datetime import date
from typing import Literal
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from . import store
from .legal_registry import legal_source_catalogue, form_version_status
from .workflow import QUESTION_BANK, SOURCES, readiness, worksheet
TOKEN=os.getenv("APP_ACCESS_TOKEN")
if os.getenv("APP_ENV","").lower()=="production" and not TOKEN: raise RuntimeError("APP_ACCESS_TOKEN is required in production")
app=FastAPI(title="California Eviction Resolution Agent",version="0.1.0",description="Dual-party case workflow MVP; not legal advice.")
app.mount("/static",StaticFiles(directory="static"),name="static")
def guard(authorization: str|None=Header(default=None)):
 if TOKEN and not hmac.compare_digest((authorization or "").removeprefix("Bearer ").strip(),TOKEN): raise HTTPException(401,"Valid bearer token required")
class CaseIn(BaseModel):
 party_role:Literal["tenant","landlord"]
 property_address:str=Field(min_length=5,max_length=500)
 county:Literal["Santa Barbara","Los Angeles"]
 city:str|None=None
 case_stage:Literal["pre_notice","notice_received","complaint_filed","summons_served","active_case","post_judgment","other"]="other"
 contact_name:str|None=None
class AnswerIn(BaseModel):
 question_id:str
 answer:str=Field(min_length=1,max_length=12000)
class EvidenceIn(BaseModel):
 kind:Literal["agreement","notice","proof_of_service","court_papers","rent_ledger","payment_receipt","communication","incident_report","photo_video","regulatory_agreement","other"]
 title:str=Field(min_length=1,max_length=240)
 source_date:str|None=None
 description:str|None=None
 document_text:str|None=Field(default=None,max_length=30000)
 verification_status:Literal["ASSERTED","UNVERIFIED","REVIEWED"]="ASSERTED"
class EventIn(BaseModel):
 event_type:str=Field(min_length=1,max_length=100)
 payload:dict={}
@app.on_event("startup")
def startup():store.init_db()
@app.get("/health")
def health():return {"status":"ok","version":app.version}
@app.get("/",response_class=HTMLResponse)
def home():
 with open("static/index.html",encoding="utf-8") as f:return f.read()
@app.get("/api/config",dependencies=[Depends(guard)])
def config():return {"counties":["Santa Barbara","Los Angeles"],"sources":SOURCES,"disclaimer":"Information and workflow assistance only; not legal advice, representation, or court filing."}
@app.get("/api/legal/sources",dependencies=[Depends(guard)])
def legal_sources():return {"reviewed_at":"2026-12-31","sources":legal_source_catalogue()}
@app.get("/api/legal/forms/{form_id}",dependencies=[Depends(guard)])
def legal_form_status(form_id:str):
 return form_version_status(form_id,as_of=date.today())
@app.get("/api/questions/{role}",dependencies=[Depends(guard)])
def questions(role:str):
 if role not in QUESTION_BANK:raise HTTPException(404,"Unknown party role")
 return {"role":role,"questions":QUESTION_BANK[role]}
@app.post("/api/cases",status_code=201,dependencies=[Depends(guard)])
def new_case(d:CaseIn):return store.create_case(d.model_dump())
@app.get("/api/cases",dependencies=[Depends(guard)])
def cases():return store.list_cases()
def require_case(cid):
 c=store.get_case(cid)
 if not c:raise HTTPException(404,"Case not found")
 return c
@app.get("/api/cases/{cid}",dependencies=[Depends(guard)])
def detail(cid:str):return require_case(cid)
@app.post("/api/cases/{cid}/answers",status_code=201,dependencies=[Depends(guard)])
def answer(cid:str,d:AnswerIn):
 c=require_case(cid)
 if d.question_id not in {q["id"] for q in QUESTION_BANK[c["party_role"]]}:raise HTTPException(422,"Question does not belong to this party workflow")
 return store.add_answer(cid,d.question_id,d.answer)
@app.post("/api/cases/{cid}/evidence",status_code=201,dependencies=[Depends(guard)])
def evidence(cid:str,d:EvidenceIn):
 require_case(cid);return store.add_evidence(cid,d.model_dump())
@app.post("/api/cases/{cid}/events",status_code=201,dependencies=[Depends(guard)])
def event(cid:str,d:EventIn):
 require_case(cid);store.add_custom_event(cid,d.event_type,d.payload);return {"recorded":True}
@app.get("/api/cases/{cid}/readiness",dependencies=[Depends(guard)])
def assess(cid:str):
 c=require_case(cid);return readiness(c,c["answers"],c["evidence"])
@app.get("/api/cases/{cid}/worksheet",response_class=PlainTextResponse,dependencies=[Depends(guard)])
def draft(cid:str):
 c=require_case(cid);return PlainTextResponse(worksheet(c,c["answers"],c["evidence"]),media_type="text/markdown")
