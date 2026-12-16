"""Export independent, reproducible source snapshots without publishing new repositories."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

PROJECTS=("visual-search-lab","spiking-learning-lab","ranking-lab","tracking-lab","business-analytics-lab")
SUFFIXES={".py",".mjs",".html",".svg",".md",".txt"}
SOURCE="https://github.com/mehdimt/mehdimt"

def tracked(root,*paths):
    raw=subprocess.check_output(["git","-C",str(root),"ls-files","-z","--",*paths])
    return sorted(p for p in raw.decode("utf-8").split("\0") if p)

def checks(project):
    installs=["python -m pip install -r requirements-benchmarks.txt"]
    if project=="spiking-learning-lab":
        installs=["python -m pip install -r projects/spiking-learning-lab/requirements.txt"]
    if project=="visual-search-lab":
        installs+=["python -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu",
                   "python -m pip install -r projects/visual-search-lab/requirements-semantic.txt"]
    steps=["name: Project unit checks","on: [push, pull_request]","permissions:","  contents: read","jobs:","  tests:","    runs-on: ubuntu-24.04","    steps:","      - uses: actions/checkout@v4","      - uses: actions/setup-python@v5","        with:","          python-version: '3.12'"]
    for cmd in installs:
        steps.append("      - run: "+cmd)
    steps.append("      - run: python -m unittest discover -s projects/"+project+" -v")
    if project=="ranking-lab":
        steps+=["      - uses: actions/setup-node@v4","        with:","          node-version: '24'","      - run: node --test projects/ranking-lab/ranking.test.mjs"]
    if project!="spiking-learning-lab":
        steps.append("      - run: python -m unittest discover -s tools -v")
    return "\n".join(steps)+"\n"

def collect(root,project,commit):
    if project not in PROJECTS:
        raise ValueError("Unknown project")
    prefix="projects/"+project+"/"
    entries={}
    for name in tracked(root,prefix):
        p=PurePosixPath(name)
        if not name.startswith(prefix) or ".." in p.parts or p.suffix not in SUFFIXES or any(part.startswith(".") for part in p.parts):
            raise ValueError("Unexpected project file: "+name)
        source=root/name
        if source.is_symlink() or not source.is_file():
            raise ValueError("Only ordinary files may be exported")
        entries[name]=source.read_bytes()
    if prefix+"README.md" not in entries:
        raise ValueError("Missing project guide")
    if project!="spiking-learning-lab":
        for name in ("tools/dataio.py","tools/test_dataio.py","requirements-benchmarks.txt"):
            entries[name]=(root/name).read_bytes()
    entries["DATA_SOURCES.md"]=(root/"DATA_SOURCES.md").read_bytes()
    entries[".gitignore"]=(root/".gitignore").read_bytes()
    guide=entries[prefix+"README.md"].decode()
    guide=guide.replace("../../EVALUATION.md",SOURCE+"/blob/"+commit+"/EVALUATION.md").replace("../../dashboard/",SOURCE+"/tree/"+commit+"/dashboard/").replace("../../README.md",SOURCE+"/blob/"+commit+"/README.md")
    entries[prefix+"README.md"]=guide.encode()
    title=guide.splitlines()[0].removeprefix("# ")
    entries["README.md"]=(f"# {title}\n\n"
      f"Independent source snapshot from [Mehdi Talebi's engineering portfolio]({SOURCE}).\n\n"
      f"**Source revision:** [{commit[:12]}]({SOURCE}/commit/{commit}). "
      "This export preserves the original project layout and implementation. It is not a separately published repository yet.\n\n"
      f"[Project guide: architecture, measured evidence and exact run commands]({prefix}README.md)\n\n"
      f"[Full portfolio evaluation]({SOURCE}/blob/{commit}/EVALUATION.md) · [Data sources](DATA_SOURCES.md) · [Setup](REPRODUCE.md)\n\n"
      "The included CI runs project unit checks; full real-data and browser evidence is in the source portfolio. "
      "No dataset, trained weights, credentials or generated reports are included. Review third-party terms before redistribution. "
      "No new software license is granted by this export.\n").encode()
    entries["REPRODUCE.md"]=(f"# Reproduce {title}\n\nUse Python 3.12 and, where needed, Node.js 24. Create a virtual environment and follow the "
      f"[exact project commands]({prefix}README.md#reproduce-from-the-repository-root). "
      "All commands use the preserved project directory. Public datasets are downloaded locally under their original terms. "
      "The independent workflow runs unit tests; the original portfolio workflow also runs actual data experiments and browser checks.\n").encode()
    entries[".github/workflows/checks.yml"]=checks(project).encode()
    return entries

def verify(path,project,commit):
    prefix="projects/"+project+"/"
    with ZipFile(path) as z:
        names=z.namelist()
        if len(set(names))!=len(names) or z.testzip() is not None:
            raise ValueError("Invalid archive")
        manifest=json.loads(z.read("SOURCE.json"))
        if manifest["project"]!=project or manifest["source_commit"]!=commit:
            raise ValueError("Source identity mismatch")
        if set(names)!=set(manifest["files"])|{"SOURCE.json"}:
            raise ValueError("Unexpected archive entries")
        for name,digest in manifest["files"].items():
            p=PurePosixPath(name)
            if p.is_absolute() or ".." in p.parts or (name.startswith("projects/") and not name.startswith(prefix)):
                raise ValueError("Unexpected path")
            if hashlib.sha256(z.read(name)).hexdigest()!=digest:
                raise ValueError("Source hash mismatch")
        if not {prefix+"README.md","README.md","REPRODUCE.md",".github/workflows/checks.yml"}<=set(names):
            raise ValueError("Missing required files")

def export(root,out):
    commit=subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()
    out.mkdir(parents=True,exist_ok=True)
    for project in PROJECTS:
        entries=collect(root,project,commit)
        manifest={"format_version":1,"project":project,"source_commit":commit,
                  "files":{name:hashlib.sha256(value).hexdigest() for name,value in sorted(entries.items())}}
        entries["SOURCE.json"]=(json.dumps(manifest,indent=2)+"\n").encode()
        target=out/(project+".zip")
        with ZipFile(target,"w") as z:
            for name,value in sorted(entries.items()):
                info=ZipInfo(name,(1980,1,1,0,0,0))
                info.compress_type=ZIP_DEFLATED
                info.external_attr=0o100644<<16
                z.writestr(info,value)
        verify(target,project,commit)
        print("Verified",target.name,len(entries),"files")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    export(Path(__file__).resolve().parents[1],a.out)
