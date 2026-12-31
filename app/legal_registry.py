"""Fail-closed legal source and jurisdiction routing metadata; not a legal rules engine."""
from datetime import date

LEGAL_SOURCES = [
 {"id":"ca-courts-forms","title":"California Courts official forms catalogue","url":"https://selfhelp.courts.ca.gov/find-forms/all-by-category","authority":"Judicial Council of California","status":"OFFICIAL_PRIMARY","retrieval_date":"2026-12-31","notes":"Verify the exact live form revision before each use."},
 {"id":"ca-ud105","title":"California Courts UD-105 page","url":"https://selfhelp.courts.ca.gov/jcc-form/UD-105","authority":"Judicial Council of California","status":"OFFICIAL_GUIDANCE","retrieval_date":"2026-12-31","notes":"Live page displayed effective 2026-01-01 on retrieval date."},
 {"id":"ca-ud100","title":"California Courts UD-100 page","url":"https://selfhelp.courts.ca.gov/jcc-form/UD-100","authority":"Judicial Council of California","status":"OFFICIAL_GUIDANCE","retrieval_date":"2026-12-31","notes":"Live page displayed effective 2026-07-01 on retrieval date."},
 {"id":"jcc-2027-ud-revisions","title":"Judicial Council action on 2027 unlawful-detainer forms","url":"https://jcc.legistar.com/LegislationDetail.aspx?GUID=D47B59D7-461F-4FF7-9FE1-D96DE114F54E&ID=8280772","authority":"Judicial Council of California","status":"OFFICIAL_ACTION","retrieval_date":"2026-12-31","notes":"Council action dated 2026-10-16 addresses SUM-130, UD-100, UD-105, UD-116 for 2027-01-01. Verify the published forms; draft PDFs are not substitutes."},
 {"id":"ccp-41545","title":"California Code of Civil Procedure section 415.45","url":"https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=CCP&sectionNum=415.45","authority":"California Legislature","status":"OFFICIAL_PRIMARY","retrieval_date":"2026-12-31","notes":"AB 747 provisions include 2027-01-01 operative provisions; verify current operative text."},
 {"id":"ccp-41220","title":"California Code of Civil Procedure section 412.20","url":"https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=CCP&sectionNum=412.20","authority":"California Legislature","status":"OFFICIAL_PRIMARY","retrieval_date":"2026-12-31","notes":"AB 863 amendments include a Judicial Council summons-form requirement by 2027-01-01."},
 {"id":"sb-city-just-cause","title":"City of Santa Barbara Just Cause Evictions Ordinance","url":"https://santabarbaraca.gov/services/housing-human-services/affordable-housing/rent-stabilization/just-cause-ordinance","authority":"City of Santa Barbara","status":"OFFICIAL_GUIDANCE","retrieval_date":"2026-12-31","notes":"Verify current code, eligibility, exemptions, and effective dates. Temporary protections were described as ending 2026-12-31."},
 {"id":"sb-city-title26","title":"City of Santa Barbara Housing Regulations Title 26","url":"https://ecode360.com/44109324","authority":"City of Santa Barbara","status":"OFFICIAL_PRIMARY","retrieval_date":"2026-12-31","notes":"Verify current Chapters 26.50 and 26.60, adopted text, amendments, exemptions, and effective dates."},
 {"id":"la-county-rstpo","title":"Los Angeles County Rent Stabilization and Tenant Protections Ordinance","url":"https://dcba.lacounty.gov/rentstabilizationprogram/","authority":"Los Angeles County DCBA","status":"OFFICIAL_GUIDANCE","retrieval_date":"2026-12-31","notes":"County guidance describes unincorporated-area coverage. Verify address and exemptions; incorporated cities have separate rules."},
 {"id":"ca-leginfo","title":"California Legislative Information","url":"https://leginfo.legislature.ca.gov/","authority":"California Legislature","status":"OFFICIAL_PRIMARY","retrieval_date":"2026-12-31","notes":"Retrieve operative text, chaptered bill, amendment history, and effective/operative dates."},
]

FORM_VERSIONS = {
 "SUM-130":{"public_revision":"2026-01-01","next_transition":"2027-01-01","note":"2027 revision addressed by Judicial Council action; verify published form."},
 "UD-100":{"public_revision":"2026-07-01","next_transition":"2027-01-01","note":"2027 revision addressed by Judicial Council action; verify published form."},
 "UD-105":{"public_revision":"2026-01-01","next_transition":"2027-01-01","note":"2027 revision addressed by Judicial Council action; verify published form."},
 "UD-116":{"public_revision":"2003-07-01","next_transition":"2027-01-01","note":"2027 revision addressed by Judicial Council action; verify published form."},
 "UD-150":{"public_revision":"2005-01-01","next_transition":None,"note":"No 2027 revision identified in reviewed action; verify current catalogue."},
}

def legal_source_catalogue():
    return [dict(item) for item in LEGAL_SOURCES]

def form_version_status(form_id, as_of=None, official_release_verified=False):
    form_id = form_id.upper().strip()
    item = FORM_VERSIONS.get(form_id)
    if item is None:
        return {"form_id":form_id,"status":"UNKNOWN_FORM","usable":False,
                "instruction":"Locate the form in the current official Judicial Council catalogue."}
    today = as_of or date.today()
    transition = date.fromisoformat(item["next_transition"]) if item["next_transition"] else None
    if official_release_verified:
        status, usable = "OFFICIAL_RELEASE_VERIFIED", True
    elif transition and today >= transition:
        status, usable = "REVALIDATE_REQUIRED", False
    else:
        status, usable = "REVALIDATE", False
    return {"form_id":form_id,"public_revision":item["public_revision"],"status":status,
            "usable":usable,"next_transition":item["next_transition"],"instruction":item["note"],
            "official_catalogue_url":"https://selfhelp.courts.ca.gov/find-forms/all-by-category"}

def resolve_jurisdiction(county, city=None, incorporated_status="unknown",
                         boundary_verified=False, property_type=None):
    county_norm = " ".join((county or "").lower().replace(" county","").split())
    city_norm = " ".join((city or "").lower().split())
    if county_norm not in {"santa barbara","los angeles"}:
        return {"status":"OUT_OF_SCOPE","county":county,"city":city,"local_sources":[],
                "requires_human_review":True,"reason":"This MVP only routes Santa Barbara and Los Angeles County research."}
    if not boundary_verified or incorporated_status == "unknown":
        return {"status":"UNRESOLVED","county":county,"city":city,
                "incorporated_status":incorporated_status,"local_sources":[],
                "requires_human_review":True,
                "reason":"A typed city name is not address-level boundary evidence.",
                "next_step":"Verify the parcel/address against an authoritative city or county boundary source."}
    sources = []
    if county_norm == "santa barbara" and incorporated_status == "incorporated" and city_norm == "santa barbara":
        sources = ["sb-city-just-cause","sb-city-title26"]
    elif county_norm == "los angeles" and incorporated_status == "unincorporated":
        sources = ["la-county-rstpo"]
    return {"status":"ROUTED_FOR_RESEARCH" if sources else "LOCAL_LAW_RESEARCH_REQUIRED",
            "county":"Santa Barbara" if county_norm == "santa barbara" else "Los Angeles",
            "city":city,"incorporated_status":incorporated_status,"property_type":property_type,
            "local_sources":sources,"requires_human_review":True,
            "reason":"Candidate sources identified; verify coverage, exemptions, unit type, and effective dates." if sources
                     else "Research the named city or unincorporated area; do not infer county ordinance coverage."}
