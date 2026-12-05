"""Test new iCIMS and SuccessFactors readers. Writes tools/probe4_results.json."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import sources as S  # noqa: E402
S.HTTP_TIMEOUT = 20
S.HTTP_RETRIES = 2
HERE = os.path.dirname(__file__)
TESTS = [("Cotiviti", "icims", {"host": "globalcareers-cotiviti.icims.com"}),
         ("Gainwell Technologies", "rmk", {"host": "jobs.gainwelltechnologies.com"})]
PAGES = {"icims_plain": "https://globalcareers-cotiviti.icims.com/jobs/search?ss=1",
         "icims_sitemap": "https://globalcareers-cotiviti.icims.com/sitemap.xml",
         "icims_job": "https://globalcareers-cotiviti.icims.com/jobs/17199/delivery-manager/job",
         "icims_intro": "https://globalcareers-cotiviti.icims.com/jobs/intro?hashed=-435620891",
         "icims_rss": "https://globalcareers-cotiviti.icims.com/jobs/search?ss=1&in_iframe=1&pr=0&schemaId=&o=",
         "careers_site": "https://www.cotiviti.com/careers",
         "icims_p0": "https://globalcareers-cotiviti.icims.com/jobs/search?ss=1&in_iframe=1&pr=0",
         "rmk_p0": "https://jobs.gainwelltechnologies.com/search/?q=&startrow=0"}
res = {"tests": [], "html": {}}
for name, ats, c in TESTS:
    try:
        jobs = S.FETCHERS[ats](c)
        res["tests"].append({"name": name, "ok": True, "india": len(jobs),
                             "sample": [f"{j['title']} | {j['location']} | {j['url']}" for j in jobs[:25]]})
    except Exception as e:  # noqa
        res["tests"].append({"name": name, "ok": False, "error": f"{type(e).__name__}: {e}"[:200]})
for k, u in PAGES.items():
    try:
        h = S.http_text(u)
        i = max(h.find("/jobs/1"), h.find("data-row"), h.find("icims"), 0)
        res["html"][k] = {"len": len(h), "snip": h[max(0, i - 1500): i + 3000]}
    except Exception as e:  # noqa
        res["html"][k] = {"error": str(e)[:200]}
json.dump(res, open(os.path.join(HERE, "probe4_results.json"), "w"), indent=1)
