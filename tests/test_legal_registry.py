import unittest
from datetime import date
from app.legal_registry import FORM_VERSIONS, form_version_status, legal_source_catalogue, resolve_jurisdiction

class LegalRegistryTests(unittest.TestCase):
 def test_catalogue_uses_https_and_retrieval_dates(self):
  items=legal_source_catalogue()
  self.assertTrue(all(x["url"].startswith("https://") for x in items))
  self.assertTrue(all(x["retrieval_date"]=="2026-12-31" for x in items))
  self.assertIn("ca-leginfo",{x["id"] for x in items})
 def test_catalogue_is_defensive_copy(self):
  x=legal_source_catalogue();x[0]["title"]="tampered"
  self.assertNotEqual(legal_source_catalogue()[0]["title"],"tampered")
 def test_unknown_form_fails_closed(self):
  r=form_version_status("UD-999",date(2027,1,1))
  self.assertEqual(r["status"],"UNKNOWN_FORM");self.assertFalse(r["usable"])
 def test_2027_transition_requires_revalidation(self):
  r=form_version_status("UD-105",date(2027,1,1))
  self.assertEqual(r["status"],"REVALIDATE_REQUIRED");self.assertFalse(r["usable"])
  self.assertEqual(r["public_revision"],"2026-01-01")
 def test_verified_release_requires_explicit_flag(self):
  r=form_version_status("UD-105",date(2027,1,1),official_release_verified=True)
  self.assertEqual(r["status"],"OFFICIAL_RELEASE_VERIFIED");self.assertTrue(r["usable"])
 def test_all_forms_fail_closed_after_transition(self):
  for form in FORM_VERSIONS:
   self.assertFalse(form_version_status(form,date(2027,1,2))["usable"])
 def test_city_name_alone_is_not_boundary_evidence(self):
  r=resolve_jurisdiction("Santa Barbara County","Santa Barbara","incorporated",False)
  self.assertEqual(r["status"],"UNRESOLVED");self.assertEqual(r["local_sources"],[])
 def test_santa_barbara_city_candidate_sources(self):
  r=resolve_jurisdiction("Santa Barbara County","Santa Barbara","incorporated",True,"residential")
  self.assertEqual(r["status"],"ROUTED_FOR_RESEARCH")
  self.assertIn("sb-city-just-cause",r["local_sources"]);self.assertTrue(r["requires_human_review"])
 def test_la_county_ordinance_not_assumed_inside_city(self):
  r=resolve_jurisdiction("Los Angeles County","Los Angeles","incorporated",True)
  self.assertEqual(r["status"],"LOCAL_LAW_RESEARCH_REQUIRED")
  self.assertNotIn("la-county-rstpo",r["local_sources"])
 def test_la_unincorporated_candidate_source(self):
  r=resolve_jurisdiction("Los Angeles County",None,"unincorporated",True)
  self.assertEqual(r["local_sources"],["la-county-rstpo"])
 def test_other_sb_municipality_not_misclassified(self):
  r=resolve_jurisdiction("Santa Barbara County","Goleta","incorporated",True)
  self.assertEqual(r["status"],"LOCAL_LAW_RESEARCH_REQUIRED")
  self.assertNotIn("sb-city-just-cause",r["local_sources"])
 def test_out_of_scope(self):
  self.assertEqual(resolve_jurisdiction("Ventura County","Ventura",boundary_verified=True)["status"],"OUT_OF_SCOPE")

if __name__=="__main__": unittest.main()
