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
        for width,height,name in [(1440,960,"desktop"),(390,844,"mobile")]:
            page=browser.new_page(viewport={"width":width,"height":height},color_scheme="dark")
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.goto(a.html.resolve().as_uri())
            page.get_by_text("5 / 5 reports available",exact=True).wait_for()
            for tab,heading in [("Object tracking","Synthetic tracking stress test"),("Visual search","Actual held-out image retrieval"),
                                ("Recommendation","Chronological — train-observed catalog"),("Retail analytics","Rolling-origin forecast"),("Spiking learning","Method comparison")]:
                page.get_by_role("button",name=tab,exact=True).click()
                page.get_by_role("heading",name=heading,exact=True).wait_for()
                if tab=="Visual search":
                    page.get_by_label("Query category").select_option("9")
                    images=page.locator(".gallery img")
                    assert images.count()==6
                    page.wait_for_function("Array.from(document.querySelectorAll('.gallery img')).every(i=>i.complete&&i.naturalWidth>0)")
                if tab=="Recommendation":
                    page.get_by_label("Metric",exact=True).first.select_option("ndcg_at_k")
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1"),f"Overflow {name}/{tab}"
                assert not errors,errors
                page.screenshot(path=str(a.out/f"{name}-{tab.lower().replace(' ','-')}.png"),full_page=True)
            page.close()
        browser.close()
    print("Verified 10 project/viewport combinations and real image rendering")
