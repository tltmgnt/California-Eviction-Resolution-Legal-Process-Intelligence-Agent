"""Deterministic dual-party workflow; not legal advice."""
QUESTION_BANK = {
 "tenant": [
  {"id":"tenancy","stage":"Tenancy","question":"What are the agreement start date, term, renewal language, and amendments?","why":"Establish the contractual timeline."},
  {"id":"property","stage":"Property","question":"What is the complete rental address, city, unit, and ZIP?","why":"Local law depends on the exact property jurisdiction."},
  {"id":"notice","stage":"Notice","question":"What notice did you receive, its printed date, actual receipt date, and complete text?","why":"Separate notice date from delivery date."},
  {"id":"service","stage":"Service","question":"How was each notice delivered, and what proof of service or mailing do you have?","why":"Service requirements depend on the document and governing law."},
  {"id":"court","stage":"Court","question":"Have you received a Summons and Complaint—Unlawful Detainer? State the service date and method.","why":"Court response periods are short; verify immediately."},
  {"id":"allegations","stage":"Allegations","question":"For each complaint paragraph, do you admit, deny, lack knowledge, or partly admit it?","why":"Respond to actual numbered allegations; never guess."},
  {"id":"rent","stage":"Accounting","question":"What amount is claimed, and what ledger, receipts, credits, or subsidies can you document?","why":"Reconcile charges and payments."},
  {"id":"communications","stage":"Communications","question":"What emails, texts, warnings, meeting invitations, and responses exist?","why":"Preserve complete threads and timestamps."},
  {"id":"conditions","stage":"Other issues","question":"Are repairs, habitability, retaliation, discrimination, accommodations, or subsidy rules relevant?","why":"These may need specialized legal review."},
  {"id":"outcome","stage":"Resolution","question":"What outcome are you seeking?","why":"Clarify goals without predicting a court result."}
 ],
 "landlord": [
  {"id":"authority","stage":"Authority","question":"Who owns the property, what entity is the landlord, and what authority does the representative have?","why":"Confirm proper party and authority."},
  {"id":"property","stage":"Property","question":"What is the exact address, city, unit type, and incorporated/unincorporated status?","why":"Local coverage and exemptions vary."},
  {"id":"tenancy","stage":"Tenancy","question":"What agreement, amendments, renewal terms, occupants, and tenancy dates apply?","why":"Establish contractual context."},
  {"id":"ground","stage":"Legal basis","question":"What precise legal ground is relied on, and what specific facts support it?","why":"A label is not evidence of required facts."},
  {"id":"notice","stage":"Notice","question":"What exact notice was served, what did it demand, and what cure period or disclosures appear?","why":"Check notice content against current law."},
  {"id":"service","stage":"Service","question":"Who served it, when, by what method, and what diligence and mailing records exist?","why":"Preserve proof and supporting records."},
  {"id":"cure","stage":"Cure","question":"If the alleged breach could be cured, what opportunity and instructions were provided?","why":"Cure rules depend on the legal ground."},
  {"id":"rent","stage":"Accounting","question":"Provide an itemized ledger of rent, payments, credits, subsidies, fees, and claimed damages.","why":"Amounts must reconcile to source records."},
  {"id":"evidence","stage":"Evidence","question":"What contemporaneous records support the claim, and what evidence may contradict it?","why":"Review favorable and unfavorable evidence."},
  {"id":"court","stage":"Court","question":"Has a complaint been filed or served? Provide case number, filing date, service details, and court dates.","why":"Verify procedural status and deadlines."},
  {"id":"outcome","stage":"Resolution","question":"What lawful resolution would be acceptable?","why":"Explore voluntary settlement options."}
 ]
}
SOURCES = [
 {"name":"California Courts — tenant response","url":"https://selfhelp.courts.ca.gov/eviction-tenant/respond"},
 {"name":"California Judicial Council forms","url":"https://courts.ca.gov/forms"},
 {"name":"Santa Barbara Municipal Code","url":"https://library.municode.com/ca/santa_barbara/codes/code_of_ordinances"},
 {"name":"LA County Rent Stabilization","url":"https://dcba.lacounty.gov/rentstabilization/"},
 {"name":"City of Los Angeles Housing Department","url":"https://housing.lacity.org/"},
 {"name":"California Legislative Information","url":"https://leginfo.legislature.ca.gov/"}
]
def readiness(case, answers, evidence):
 answered = {a["question_id"] for a in answers if a["answer"].strip()}
 questions = QUESTION_BANK[case["party_role"]]
 missing = [q for q in questions if q["id"] not in answered]
 types = {e["kind"] for e in evidence}
 required = {"agreement","notice","proof_of_service","court_papers"} if case["party_role"] == "tenant" else {"agreement","notice","proof_of_service","rent_ledger"}
 return {
  "status":"INCOMPLETE" if missing or required-types else "READY_FOR_HUMAN_REVIEW",
  "answered_questions":len(questions)-len(missing),"total_questions":len(questions),
  "unanswered_questions":missing,"missing_evidence_categories":sorted(required-types),
  "jurisdiction_status":"UNRESOLVED—verify exact city boundary, property type, and exemptions",
  "deadline_status":"NOT CALCULATED—verify document, service method/date, court calendar, and current rules",
  "legal_conclusion_status":"NOT PROVIDED—requires current authority review and, where appropriate, licensed counsel"
 }
def worksheet(case, answers, evidence):
 role = case["party_role"]
 title = "Tenant Answer preparation worksheet" if role == "tenant" else "Landlord notice and complaint review worksheet"
 lines = [ "# " + title, "", "> WORKING DRAFT ONLY — not a court form, legal advice, or filing-ready document.", "",
  "- Case ID: " + case["id"], "- Property: " + case["property_address"], "- County: " + case["county"], "- City: " + (case.get("city") or "Not supplied"), "- Stage: " + case["case_stage"], "", "## Recorded answers", "" ]
 for a in answers: lines += ["### " + a["question_id"], a["answer"], ""]
 lines += ["## Evidence register",""]
 for e in evidence: lines += ["- " + e["kind"] + " — " + e["title"] + " (" + e["verification_status"] + ")"]
 if not evidence: lines += ["- No evidence registered."]
 lines += ["","## Human review required","- Match statements to actual pleadings and paragraph numbers.","- Verify court, current forms, service, filing method, fees, and deadlines.","- Do not file or serve this worksheet as a pleading.","- Seek qualified legal advice where needed."]
 return "\n".join(lines)
