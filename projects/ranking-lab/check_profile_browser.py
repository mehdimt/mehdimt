"""Browser and HTTP acceptance with actual locally downloaded MovieLens training data."""
import argparse
import json
from pathlib import Path
import threading
from http.server import HTTPServer
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright
from profile_api import Catalog,handler

def run(dataset):
    c=Catalog(dataset)
    title=c.titles[0]
    with HTTPServer(("127.0.0.1",0),handler(c)) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f"http://127.0.0.1:{server.server_port}"
        try:
            with urlopen(base+"/healthz",timeout=10) as r:
                assert json.load(r)["status"]=="ok"
            try:
                urlopen(Request(base+"/v1/recommend",b'{"liked":[true]}',{"Content-Type":"application/json"}),timeout=10)
            except HTTPError as e:
                assert e.code==400
            else:
                raise AssertionError("Invalid preference accepted")
            with sync_playwright() as pw:
                browser=pw.chromium.launch()
                for width in [390,1440]:
                    page=browser.new_page(viewport={"width":width,"height":900})
                    errors=[]
                    page.on("pageerror",lambda e:errors.append(str(e)))
                    page.goto(base)
                    page.get_by_text("30 catalog results.",exact=True).wait_for()
                    page.get_by_role("button",name="Get recommendations").click()
                    page.get_by_text("10 recommendations returned.",exact=True).wait_for()
                    assert page.locator("#mode").inner_text()=="Popularity baseline"
                    page.get_by_label("Search movies by title").fill(title)
                    page.get_by_role("button",name="Search",exact=True).click()
                    page.get_by_role("button",name="Like "+title,exact=True).click()
                    assert page.get_by_role("button",name="Like "+title,exact=True).get_attribute("aria-pressed")=="true"
                    page.get_by_role("button",name="Get recommendations").click()
                    page.get_by_text("10 recommendations returned.",exact=True).wait_for()
                    assert page.locator("#mode").inner_text()=="Personalized hybrid ranking"
                    expected=c.profile({"liked":[1],"k":10})
                    actual=page.locator("#results li").evaluate_all("els=>els.map(e=>Number(e.dataset.movieId))")
                    assert actual==[x["id"] for x in expected["recommendations"]] and 1 not in actual
                    page.get_by_role("button",name="Clear preferences").click()
                    assert page.locator("#results li").count()==0
                    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1")
                    assert not errors,errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()
    print("Real MovieLens browser and HTTP acceptance passed at mobile and desktop widths")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("dataset",type=Path)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    run(a.dataset)
    report=json.loads(a.report.read_text())
    report["browser_profile_acceptance"]={"actual_training_data":True,"viewport_widths":[390,1440],"cold_and_personalized":True,"direct_ranking_parity":True,"invalid_profile_rejected":True}
    a.report.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
