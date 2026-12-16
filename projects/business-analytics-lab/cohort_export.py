"""Export cohort counts and observed retention without customer-level records."""
import argparse
import csv
import json
from pathlib import Path
from decimal import Decimal
from datetime import date

def month_index(s):
    if len(s)!=7:
        raise ValueError("Invalid month")
    d=date.fromisoformat(s+"-01")
    return d.year*12+d.month-1

def rows(report):
    end=month_index(report["monthly"][-1]["month"])
    for cohort in report["cohorts"]:
        start=cohort["first_observed_month"]
        max_offset=end-month_index(start)
        count=cohort["customers"]
        rates=cohort["active_by_month_offset"]
        if max_offset<0 or type(count) is not int or count<1 or Decimal(str(rates["0"]))!=1:
            raise ValueError("Invalid cohort")
        for offset in range(max_offset+1):
            value=Decimal(str(rates.get(str(offset),0)))
            if not value.is_finite() or not 0<=value<=1:
                raise ValueError("Invalid rate")
            yield {"cohort":start,"month_offset":offset,"cohort_size":count,"observed_active_share":str(value),
                   "boundary_month":offset==max_offset or (offset==0 and start==report["monthly"][0]["month"])}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("report",type=Path)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    data=json.loads(a.report.read_text())
    with a.out.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=["cohort","month_offset","cohort_size","observed_active_share","boundary_month"])
        writer.writeheader()
        writer.writerows(rows(data))
