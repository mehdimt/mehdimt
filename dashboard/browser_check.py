"""End-to-end check of the actual generated standalone HTML report."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("html",type=Path)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width,height,name in [(1440,960,"desktop"),(390,844,"mobile"),(320,800,"narrow")]:
            page=browser.new_page(viewport={"width":width,"height":height},color_scheme="light" if name=="narrow" else "dark")
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.goto(a.html.resolve().as_uri())
            page.get_by_text("5 / 5 reports available",exact=True).wait_for()
            for tab,heading in [("Object tracking","Synthetic tracking stress test"),("Visual search","Actual held-out image retrieval"),
                                ("Recommendation","Chronological — train-observed catalog"),("Retail analytics","Rolling-origin forecast"),("Spiking learning","Method comparison")]:
                page.get_by_role("button",name=tab,exact=True).click()
                page.get_by_role("heading",name=heading,exact=True).wait_for()
                if tab=="Object tracking":
                    page.get_by_role("heading",name="Track lifecycle diagnostics",exact=True).wait_for()
                    page.get_by_role("heading",name="TrackEval integration — synthetic only",exact=True).wait_for()
                if tab=="Retail analytics":
                    page.get_by_role("heading",name="RFM customer bands",exact=True).wait_for()
                    cohort=page.get_by_role("combobox",name="Purchase cohort")
                    cohort.select_option(index=1)
                    assert cohort.input_value()
                    page.get_by_role("heading",name="Observed purchase cohorts",exact=True).wait_for()
                if tab=="Visual search":
                    page.get_by_role("heading",name="Paired category retrieval analysis",exact=True).wait_for()
                    page.get_by_role("heading",name="Trained model HTTP acceptance",exact=True).wait_for()
                    page.get_by_label("Query category").select_option("9")
                    images=page.locator(".gallery:not(.semantic-gallery) img")
                    assert images.count()==6
                    page.wait_for_function("Array.from(document.querySelectorAll('.gallery:not(.semantic-gallery) img')).every(i=>i.complete&&i.naturalWidth>0)")
                    page.get_by_role("heading",name="CLIP and FAISS semantic retrieval",exact=True).wait_for()
                    page.get_by_role("combobox",name="Text prompt").select_option("9")
                    assert page.locator(".semantic-gallery img").count()==5
                    page.wait_for_function("Array.from(document.querySelectorAll('.semantic-gallery img')).every(i=>i.complete&&i.naturalWidth>0)")
                if tab=="Recommendation":
                    page.get_by_role("heading",name="New-profile recommendation acceptance",exact=True).wait_for()
                    chart=page.locator(".panel").filter(has=page.get_by_role("heading",name="Method comparison",exact=True))
                    metric=chart.get_by_role("combobox",name="Metric",exact=True)
                    metric.select_option("ndcg_at_k")
                    assert metric.input_value()=="ndcg_at_k"
                    assert chart.locator(".bar").count()==6
                if tab=="Spiking learning":
                    page.get_by_role("heading",name="LIF simulation budget",exact=True).wait_for()
                    page.get_by_role("heading",name="Held-out noise robustness",exact=True).wait_for()
                    metric=page.locator(".panel").filter(has=page.get_by_role("heading",name="Method comparison",exact=True)).get_by_role("combobox",name="Metric",exact=True)
                    metric.select_option("macro_f1_mean")
                    assert metric.input_value()=="macro_f1_mean"
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1"),f"Overflow {name}/{tab}"
                assert not errors,errors
                page.screenshot(path=str(a.out/f"{name}-{tab.lower().replace(' ','-')}.png"),full_page=True)
            page.close()
        browser.close()
    print("Verified 15 project/viewport combinations and real image rendering")
