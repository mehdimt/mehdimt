"""Rolling-origin monthly net sales baseline; excludes partial boundary months."""
from decimal import Decimal
import argparse
import json
from pathlib import Path


def month_index(value):
    year,month=map(int,value.split("-"))
    if not 1<=month<=12:
        raise ValueError("Invalid month")
    return year*12+month-1


def forecast(rows):
    if len(rows)<6:
        return {"status":"insufficient complete months"}
    all_months=[month_index(r["month"]) for r in rows]
    if any(b-a!=1 for a,b in zip(all_months,all_months[1:])):
        raise ValueError("Monthly series must be contiguous")
    # Dataset starts/ends at unknown day coverage; conservative exclusion.
    interior=rows[1:-1]
    values=[Decimal(r["net_sales_gbp"]) for r in interior]
    folds=[]
    for i in range(3,len(values)):
        actual=values[i]
        last=values[i-1]
        mean=sum(values[i-3:i])/3
        folds.append({"month":interior[i]["month"],"actual_gbp":str(actual),
                      "last_month_gbp":str(last),"rolling_mean_3_gbp":str(mean)})
    output={}
    for name in ("last_month","rolling_mean_3"):
        errors=[abs(Decimal(r[name+"_gbp"])-Decimal(r["actual_gbp"])) for r in folds]
        denominator=sum(abs(Decimal(r["actual_gbp"])) for r in folds)
        output[name]={"mae_gbp":str((sum(errors)/len(errors)).quantize(Decimal(".01"))),
                      "wape":float(sum(errors)/denominator) if denominator else None}
    return {"protocol":"expanding history, one-step rolling origin; boundary months excluded",
            "folds":folds,"methods":output,"evaluated_months":len(folds),
            "excluded_boundary_months":[rows[0]["month"],rows[-1]["month"]]}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    r=json.loads(a.report.read_text())
    r["forecast_backtest"]=forecast(r["monthly"])
    a.report.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print(json.dumps(r["forecast_backtest"],indent=2))
