import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("site",type=Path)
    a=p.parse_args()
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width in [320,1440]:
            page=browser.new_page(viewport={"width":width,"height":900})
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto((a.site/"index.html").resolve().as_uri())
            page.get_by_role("heading",name="Mehdi Talebi",exact=True).wait_for()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1")
            page.get_by_role("link",name="Open benchmark reports").click()
            page.get_by_text("5 / 5 reports available",exact=True).wait_for()
            page.go_back()
            page.get_by_role("link",name="Try digit recognition").click()
            page.get_by_role("button",name="Synthetic example").click()
            page.get_by_role("button",name="Classify digit").click()
            assert page.locator("#output").inner_text().startswith("Predicted digit:")
            assert not errors,errors
            page.close()
        browser.close()
    print("Static site navigation and offline demos verified at desktop and mobile widths")
