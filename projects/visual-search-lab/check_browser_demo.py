"""Real trained-model browser acceptance."""
import argparse
from pathlib import Path
import tempfile
import threading
from http.server import HTTPServer
import cv2
import torch
from playwright.sync_api import sync_playwright
from model_bundle import SearchEngine
from fashion_benchmark import read_idx
from inference_api import handler

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("bundle",type=Path)
    p.add_argument("data",type=Path)
    a=p.parse_args()
    torch.set_num_threads(2)
    engine=SearchEngine(a.bundle)
    image=read_idx(a.data/"t10k-images-idx3-ubyte.gz",3)[0]
    expected=engine.search(image,5)
    with tempfile.TemporaryDirectory() as d, HTTPServer(("127.0.0.1",0),handler(engine)) as server:
        path=Path(d)/"query.png"
        assert cv2.imwrite(str(path),image)
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser=pw.chromium.launch()
                for width in [390,1440]:
                    page=browser.new_page(viewport={"width":width,"height":900})
                    errors=[]
                    page.on("pageerror",lambda e: errors.append(str(e)))
                    page.goto(f"http://127.0.0.1:{server.server_port}/")
                    page.get_by_label("28 × 28 PNG (max 1 MiB)").set_input_files(str(path))
                    page.get_by_text("Image ready.",exact=True).wait_for()
                    page.get_by_role("button",name="Find similar images").click()
                    page.get_by_text("5 matches returned.",exact=True).wait_for()
                    assert page.locator("#prediction").inner_text()=="Predicted category: "+expected["predicted_category"]
                    assert page.locator(".card img").count()==5
                    page.wait_for_function("Array.from(document.querySelectorAll('.card img')).every(i=>i.complete&&i.naturalWidth>0)")
                    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1")
                    assert not errors,errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            thread.join()
    print("Actual CNN browser inference passed at desktop and mobile widths")
