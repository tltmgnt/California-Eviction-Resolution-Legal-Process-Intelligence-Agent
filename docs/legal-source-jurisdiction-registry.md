# Legal source, form-version, and jurisdiction registry

**Status:** initial implementation; legal coverage remains unverified. Reviewed 2026-12-31. This is a source-routing control, not a legal opinion.

## Rules
1. Prefer current primary authorities: California Legislative Information, Judicial Council forms/rules, and the relevant city/county code or adopted ordinance.
2. Record exact URL, authority, source type, retrieval date, and known effective/operative date.
3. A proposal, draft form, search excerpt, or third-party summary is not the operative form or law.
4. A form is not marked usable merely because a known revision date arrives. Verify the actual published form in the official Judicial Council catalogue and explicitly record that verification.
5. A city name is not parcel-boundary evidence. Local routing requires independently verified incorporated/unincorporated status.
6. Routing a source is not a coverage determination. Exemptions, unit type, tenancy duration, subsidies, regulatory agreements, ownership, and ordinance criteria require review.
7. Any new statute, ordinance, amendment, court rule, form, address, or boundary evidence triggers revalidation.

## 2027 transition
Judicial Council action dated October 16, 2026 addressed revisions to SUM-130, UD-100, UD-105, and UD-116 for January 1, 2027. The live California Courts catalogue retrieved December 31, 2026 still displayed earlier public revisions for UD-100 and UD-105. This implementation therefore does not assume a draft/proposed 2027 PDF is the published form. On or after January 1, 2027 these forms fail closed with REVALIDATE_REQUIRED until the official release is verified.

AB 747 includes service-of-process provisions with a January 1, 2027 operative date. AB 863 amended CCP section 412.20 and includes a Judicial Council summons-form requirement by January 1, 2027. These are change triggers, not a complete statement of law. Verify operative statutes and the actual mandatory form.

## Jurisdiction routing
- Santa Barbara County label alone does not establish that City of Santa Barbara rules apply. A verified parcel inside the incorporated City of Santa Barbara routes to its Just Cause guidance and Title 26 code. Other cities (including Goleta and Carpinteria) and unincorporated areas require separate local-law research.
- Los Angeles County RSTPO guidance describes unincorporated-area coverage. Do not presume it governs property inside one of the County's 88 incorporated cities.
- The boundary_verified argument is an assertion from a trusted boundary-verification step, not a value the agent may infer from typed city text. The MVP has no geocoder or parcel-boundary verifier.

## TECT handling
- ACCEPT: narrow source-supported fact, with date and scope.
- REJECT: unsupported claim that county-wide law applies to every property, or that a draft form is mandatory.
- REVALIDATE: new effective date, amendment, official form publication, changed address/jurisdiction, or stale source.
- ESCALATE: ambiguous boundaries, exemptions, conflicting authorities, imminent deadlines, or individualized legal interpretation.

## Sources reviewed
- California Courts forms catalogue: https://selfhelp.courts.ca.gov/find-forms/all-by-category
- UD-105: https://selfhelp.courts.ca.gov/jcc-form/UD-105
- UD-100: https://selfhelp.courts.ca.gov/jcc-form/UD-100
- Judicial Council action: https://jcc.legistar.com/LegislationDetail.aspx?GUID=D47B59D7-461F-4FF7-9FE1-D96DE114F54E&ID=8280772
- CCP 415.45: https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=CCP&sectionNum=415.45
- CCP 412.20: https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=CCP&sectionNum=412.20
- Santa Barbara City Just Cause guidance: https://santabarbaraca.gov/services/housing-human-services/affordable-housing/rent-stabilization/just-cause-ordinance
- Santa Barbara City Title 26: https://ecode360.com/44109324
- LA County RSTPO guidance: https://dcba.lacounty.gov/rentstabilizationprogram/

## Non-goals
No deadline calculation, service-validity determination, ordinance-coverage determination, court-form generation, or legal advice is implemented in this increment.
