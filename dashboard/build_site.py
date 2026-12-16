"""Build a static portfolio from an integrity-checked evidence archive."""
import argparse
import html
import json
from pathlib import Path
from zipfile import ZipFile
from check_package import verify

def build_site(archive,output,expected_commit=None,expected_run=None):
    verify(archive)
    with ZipFile(archive) as z:
        manifest=json.loads(z.read("manifest.json"))
        commit=manifest["source_commit"]
        run=str(manifest["ci_run"])
        if len(commit)!=40 or any(c not in "0123456789abcdef" for c in commit) or not run.isdigit():
            raise ValueError("Invalid provenance")
        if expected_commit is not None and commit!=expected_commit:
            raise ValueError("Evidence commit mismatch")
        if expected_run is not None and run!=str(expected_run):
            raise ValueError("Evidence run mismatch")
        if output.exists() and any(output.iterdir()):
            raise ValueError("Use an empty site directory")
        output.mkdir(parents=True,exist_ok=True)
        for src,dst in [("index.html","observatory.html"),("digit-demo.html","digit-demo.html"),("manifest.json","manifest.json")]:
            (output/dst).write_bytes(z.read(src))
    (output/"portfolio-evidence.zip").write_bytes(archive.read_bytes())
    (output/".nojekyll").write_text("")
    template=Path(__file__).with_name("site_landing.html").read_text(encoding="utf-8")
    (output/"index.html").write_text(template.replace("{{COMMIT}}",html.escape(commit[:12])).replace("{{RUN_ID}}",html.escape(run)),encoding="utf-8")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--commit")
    p.add_argument("--run-id")
    a=p.parse_args()
    build_site(a.archive,a.out,a.commit,a.run_id)
