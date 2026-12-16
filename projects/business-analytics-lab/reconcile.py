"""Exact aggregate reconciliation and safe monthly CSV export."""
import argparse
import csv
from decimal import Decimal
import json
from pathlib import Path

FIELDS=["month","gross_sales_gbp","returns_gbp","net_sales_gbp","sale_invoices","known_purchasing_customers"]

def reconcile(report):
    rows=report["monthly"]
    gross=sum((Decimal(r["gross_sales_gbp"]) for r in rows),Decimal(0))
    returns=sum((Decimal(r["returns_gbp"]) for r in rows),Decimal(0))
    net=sum((Decimal(r["net_sales_gbp"]) for r in rows),Decimal(0))
    if gross-returns!=net or any(Decimal(r["gross_sales_gbp"])-Decimal(r["returns_gbp"])!=Decimal(r["net_sales_gbp"]) for r in rows):
        raise ValueError("Financial totals do not reconcile")
    a=report["data_quality"]
    if a["accepted_rows"]+a.get("excluded_invalid",0)+a.get("excluded_positive_cancellation",0)!=a["input_rows"]:
        raise ValueError("Input row totals do not reconcile")
    if a.get("sale_rows",0)+a.get("return_rows",0)!=a["accepted_rows"]:
        raise ValueError("Accepted row classifications do not reconcile")
    return {"gross_sales_gbp":str(gross),"returns_gbp":str(returns),"net_sales_gbp":str(net),"reconciled":True}

def export(report,path):
    summary=reconcile(report)
    with path.open("w",newline="",encoding="utf-8") as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS,extrasaction="ignore")
        writer.writeheader()
        writer.writerows(report["monthly"])
    return summary

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--report",type=Path,required=True)
    p.add_argument("--csv",type=Path,required=True)
    a=p.parse_args()
    report=json.loads(a.report.read_text())
    report["reconciliation"]=export(report,a.csv)
    a.report.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps(report["reconciliation"],indent=2))
