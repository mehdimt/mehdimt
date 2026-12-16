"""Optional integration check run against downloaded MovieLens (not redistributing ratings)."""
import argparse
import json
from pathlib import Path
from recommend_movies import run

def check(path):
    cold=run(path,[],[],5)
    warm=run(path,[0,49],[99],5)
    for result,excluded in [(cold,set()),(warm,{1,50,100})]:
        rows=result["recommendations"]
        ids=[r["movie_id"] for r in rows]
        assert len(rows)==len(set(ids))==5 and not set(ids)&excluded
        assert all(r["title"].strip() for r in rows)
        assert all(a["score"]>=b["score"] for a,b in zip(rows,rows[1:]))
    assert warm==run(path,[0,49],[99],5)
    return {"cold_profile":True,"warm_profile":True,"excluded_items_absent":True,"repeatable":True,
            "returned_items_per_profile":5}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("dataset",type=Path)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    result=check(a.dataset)
    report=json.loads(a.report.read_text())
    report["profile_recommendation_acceptance"]=result
    a.report.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,indent=2))
