"""Aggregate RFM bands with transparent thresholds, no individual IDs in output."""
from collections import defaultdict
from decimal import Decimal

def summarize(customer_stats,reference):
    groups=defaultdict(lambda:{"customers":0,"gross_sales_gbp":Decimal(0)})
    for c in customer_stats.values():
        days=(reference.date()-c["last"].date()).days
        frequency=len(c["invoices"])
        gross=c["gross"]
        if days<0 or frequency<1 or gross<0:
            raise ValueError("Invalid customer observation")
        r="0–30" if days<=30 else "31–90" if days<=90 else "91+"
        f="1" if frequency==1 else "2–5" if frequency<=5 else "6+"
        m="<100" if gross<100 else "100–999.99" if gross<1000 else "1000+"
        row=groups[r,f,m]
        row["customers"]+=1
        row["gross_sales_gbp"]+=gross
    return {"protocol":"Observed recency in days, distinct sale invoices, gross positive sale value (GBP). Fixed business-rule thresholds; not learned clusters or CLV.",
            "reference_date":reference.date().isoformat() if reference else None,
            "bands":[{"recency_days":r,"frequency":f,"monetary_gbp":m,"customers":row["customers"],
                      "gross_sales_gbp":str(row["gross_sales_gbp"])} for (r,f,m),row in sorted(groups.items())],
            "known_customer_gross_sales_gbp":str(sum((r["gross_sales_gbp"] for r in groups.values()),Decimal(0)))}
