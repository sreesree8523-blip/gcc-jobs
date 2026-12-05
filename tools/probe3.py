"""Discovery round 3: health-tech companies with India teams (Teladoc and similar).
Writes tools/probe3_results.json."""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import sources as S  # noqa: E402
S.HTTP_TIMEOUT = 12
S.HTTP_RETRIES = 1
HERE = os.path.dirname(__file__)
CLUSTERS = [1, 5, 3, 12, 10, 100, 101, 102, 103, 104, 105, 108, 500, 501, 502, 503, 504, 505]

WD = [
    ("Teladoc Health", "teladoc", ["teladochealth_is_hiring"], [503]),
    ("CVS Health", "cvshealth", ["CVS_Health_Careers", "External"], None),
    ("McKesson", "mckesson", ["External_Careers", "McKesson"], None),
    ("Cardinal Health", "cardinalhealth", ["EXT", "External"], None),
    ("Abbott", "abbott", ["abbottcareers", "External"], None),
    ("IQVIA", "iqvia", ["IQVIA", "External"], None),
    ("Labcorp", "labcorp", ["External", "Labcorp"], None),
    ("Gainwell Technologies", "gainwelltechnologies", ["Gainwell", "External"], None),
    ("athenahealth", "athenahealth", ["External", "athenahealth"], None),
    ("Inovalon", "inovalon", ["Inovalon", "External"], None),
    ("Cotiviti", "cotiviti", ["Cotiviti", "External", "cotiviti_careers"], None),
    ("Zelis", "zelis", ["ZelisCareers", "Zelis", "External"], None),
    ("Evolent", "evolenthealth", ["Evolent", "External"], None),
    ("Health Catalyst", "healthcatalyst", ["HealthCatalyst", "External"], None),
    ("Veradigm", "veradigm", ["Veradigm", "External"], None),
    ("Waystar", "waystar", ["Waystar", "External"], None),
    ("R1 RCM", "r1rcm", ["R1RCM", "External"], None),
    ("Wolters Kluwer", "wk", ["External"], None),
    ("Availity", "availity", ["Availity", "External"], None),
    ("HealthEdge", "healthedge", ["HealthEdge", "External"], None),
    ("Optum / UnitedHealth", "uhg", ["UHG", "Global", "careers"], None),
]
BOARDS = ["healthcatalyst", "innovaccer", "healthedge", "waystar", "availity", "edifecs", "zelis",
          "inovalon", "cotiviti", "evolent", "athenahealth", "teladochealth", "clario", "hinge-health",
          "veradigm", "r1rcm", "innovaccerinc", "healthifyme"]


def wd_scan(row):
    name, tenant, sites, clusters = row
    for s in sites:
        for n in clusters or CLUSTERS:
            try:
                india, method, total = S.wd_probe({"tenant": tenant, "wd": n, "site": s})
                return {"name": name, "ats": "workday", "tenant": tenant, "wd": n, "site": s,
                        "india": india, "total": total, "method": method, "ok": True}
            except Exception as e:  # noqa
                last = str(e)[:80]
    return {"name": name, "ok": False, "last": last}


def board(token):
    out = []
    for ats in ("greenhouse", "lever", "ashby", "smartrecruiters"):
        try:
            jobs = S.FETCHERS[ats]({"token": token})
            out.append({"token": token, "ats": ats, "ok": True, "india": len(jobs),
                        "sample": [j["title"] + " | " + j["location"] for j in jobs[:3]]})
        except Exception as e:  # noqa
            pass
    return out


def main():
    with ThreadPoolExecutor(8) as ex:
        wd = list(ex.map(wd_scan, WD))
        bd = [x for xs in ex.map(board, BOARDS) for x in xs]
    json.dump({"workday": wd, "boards": bd}, open(os.path.join(HERE, "probe3_results.json"), "w"), indent=1)
    print(json.dumps({"workday": wd, "boards": bd}, indent=1))


if __name__ == "__main__":
    main()
