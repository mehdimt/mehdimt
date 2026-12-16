import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("html",type=Path)
    a=p.parse_args()
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width in [320,1440]:
            page=browser.new_page(viewport={"width":width,"height":900})
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(a.html.resolve().as_uri())
            assert page.locator("#grid button").count()==64
            page.get_by_role("button",name="Synthetic example").click()
            page.get_by_role("button",name="Classify digit").click()
            assert page.locator("#output").inner_text().startswith("Predicted digit:")
            page.get_by_role("button",name="Clear",exact=True).click()
            page.get_by_role("button",name="Classify digit").click()
            assert page.locator("#output").inner_text()=="Draw at least one pixel first."
            page.get_by_role("button",name="Pixel row 1 column 1").click()
            assert page.get_by_role("button",name="Pixel row 1 column 1").get_attribute("aria-pressed")=="true"
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1")
            assert not errors,errors
            page.close()
        browser.close()
    print("Offline digit demo browser acceptance passed")
