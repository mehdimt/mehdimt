"""Streaming, auditable analysis of UCI Online Retail; aggregate output only."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
import io
import json
from pathlib import Path
import zipfile
from openpyxl import load_workbook
from rfm import summarize

ZERO=Decimal(0)


def analyze(rows):
    audit=Counter()
    months=defaultdict(lambda: {"gross":ZERO,"returns":ZERO,"invoices":set(),"customers":set()})
    customer_months=defaultdict(set)
    customer_stats=defaultdict(lambda: {"last":None,"invoices":set(),"gross":ZERO})
    latest_sale=None
    countries=defaultdict(lambda: ZERO)
    for invoice,stock,description,quantity,when,price,customer,country in rows:
        audit["input_rows"]+=1
        try:
            q=Decimal(str(quantity))
            p=Decimal(str(price))
            if not invoice or not isinstance(when,datetime) or not q.is_finite() or not p.is_finite() or q!=q.to_integral_value() or p<0 or q==0:
                raise ValueError("invalid row")
        except (InvalidOperation,ValueError,TypeError):
            audit["excluded_invalid"]+=1
            continue
        is_return=q<0 or str(invoice).upper().startswith("C")
        # A positive cancellation is ambiguous; exclude rather than silently invert.
        if is_return and q>0:
            audit["excluded_positive_cancellation"]+=1
            continue
        if p==0:
            audit["zero_price_rows"]+=1
        audit["accepted_rows"]+=1
        month=when.strftime("%Y-%m")
        amount=q*p
        m=months[month]
        if is_return:
            audit["return_rows"]+=1
            m["returns"]-=amount
        else:
            audit["sale_rows"]+=1
            m["gross"]+=amount
            m["invoices"].add(str(invoice))
            if customer is not None and str(customer).strip():
                cid=str(customer)
                m["customers"].add(cid)
                customer_months[cid].add(month)
                c=customer_stats[cid]
                c["last"]=when if c["last"] is None else max(c["last"],when)
                c["invoices"].add(str(invoice))
                c["gross"]+=amount
            latest_sale=when if latest_sale is None else max(latest_sale,when)
        if customer is None or not str(customer).strip():
            audit["missing_customer_rows"]+=1
        countries[str(country or "Unknown")]+=amount
    result=[]
    for month,m in sorted(months.items()):
        result.append({"month":month,"gross_sales_gbp":str(m["gross"]),
                       "returns_gbp":str(m["returns"]),"net_sales_gbp":str(m["gross"]-m["returns"]),
                       "sale_invoices":len(m["invoices"]),"known_purchasing_customers":len(m["customers"])})
    cohorts=defaultdict(Counter)
    for periods in customer_months.values():
        first=min(periods)
        for period in periods:
            a,b=map(int,first.split("-"))
            c,d=map(int,period.split("-"))
            cohorts[first][(c-a)*12+d-b]+=1
    cohort_rows=[{"first_observed_month":month,"customers":counts[0],
                  "active_by_month_offset":{str(k):round(v/counts[0],6) for k,v in sorted(counts.items())}}
                 for month,counts in sorted(cohorts.items())]
    # Transparent business-rule segments, aggregate only; not learned clusters.
    segments=defaultdict(lambda: {"customers":0,"gross":ZERO})
    for c in customer_stats.values():
        days=(latest_sale.date()-c["last"].date()).days
        frequency=len(c["invoices"])
        label=("recent_repeat" if days<=90 and frequency>=2 else
               "recent_single" if days<=90 else "inactive_observed")
        segments[label]["customers"]+=1
        segments[label]["gross"]+=c["gross"]
    return {"currency":"GBP","data_quality":dict(audit),"monthly":result,
            "rfm":summarize(customer_stats,latest_sale),
            "customer_segments":[{"segment":k,"customers":v["customers"],"gross_sales_gbp":str(v["gross"])}
                                 for k,v in sorted(segments.items())],
            "segment_reference_date":latest_sale.date().isoformat() if latest_sale else None,
            "top_countries_by_net_sales":[{"country":name,"net_sales_gbp":str(value)}
                for name,value in sorted(countries.items(),key=lambda x:(-x[1],x[0]))[:10]],
            "cohorts":cohort_rows,"known_purchasing_customers":len(customer_months),
            "repeat_month_customers":sum(len(p)>1 for p in customer_months.values()),
            "gross_profit":None,"gross_profit_reason":"Dataset does not contain cost of goods"}


def run(path):
    with zipfile.ZipFile(path) as z:
        members=[n for n in z.namelist() if n.lower().endswith(".xlsx") and not n.startswith("__MACOSX")]
        if len(members)!=1:
            raise ValueError("Expected one workbook")
        if z.getinfo(members[0]).file_size>60*1024*1024:
            raise ValueError("Workbook exceeds bound")
        book=load_workbook(io.BytesIO(z.read(members[0])),read_only=True,data_only=True)
        try:
            sheet=book.active
            rows=sheet.iter_rows(values_only=True)
            headers=list(next(rows))
            expected=["InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country"]
            if headers[:8]!=expected:
                raise ValueError("Unexpected Online Retail schema")
            result=analyze(row[:8] for row in rows)
            result.update(dataset="UCI Online Retail",source_sheet=sheet.title,
                          period_note="First/last months may be partial; cohort activity is observed repeat purchasing, not true churn")
            return result
        finally:
            book.close()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("dataset",type=Path)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    result=run(a.dataset)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ["cohorts","monthly","top_countries_by_net_sales"]},indent=2))
