"""DocGuard recall benchmark: family-locked development and one-shot evaluation."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import threading
from time import perf_counter

import psutil

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.evaluate import KINDS, percentile, ratios, score
from src.detectors.pipeline import detect
from src.high_recall import analyze, analyze_document, fuse
from src.image_io import load_image
from src.ocr import extract_tokens
from src.runtime import OcrError, runtime_info

DATA=ROOT/"data/recall-v1"
PROFILES={
    "orientation":dict(multi=False),
    "multiline":{},
    "deskew":dict(deskew=True),
    "upscale":dict(deskew=True,upscale=True),
    "contrast":dict(deskew=True,upscale=True,mode="contrast"),
    "threshold":dict(deskew=True,upscale=True,mode="threshold"),
    "clahe":dict(deskew=True,upscale=True,mode="clahe"),
    "psm3":dict(deskew=True,upscale=True,psm=3),
    "psm11":dict(deskew=True,upscale=True,psm=11),
    "correction":dict(deskew=True,upscale=True,correction=True),
    "multipass":dict(deskew=True,upscale=True),
}


def verify_data():
    manifest=(DATA/"manifest.json").read_bytes()
    assert sha256(manifest).hexdigest()==json.loads((DATA/"lock.json").read_text())["manifest_sha256"]
    samples=json.loads(manifest)["samples"]
    assert not {s["family"] for s in samples if s["split"]=="development"} & {s["family"] for s in samples if s["split"]=="evaluation"}
    for s in samples:
        assert sha256((DATA/s["path"]).read_bytes()).hexdigest()==s["sha256"],s["id"]
    return samples


def run_profile(image, profile):
    if profile=="baseline": return detect(extract_tokens(image),*image.size)
    if profile=="selected": return analyze_document(image)
    options=PROFILES[profile]
    result=analyze(image,**options)
    if profile=="multipass":
        return fuse(result+analyze(image,**{**options,"psm":11}),*image.size)
    return result


def measured(image, profile):
    done=threading.Event(); peak=[0]
    process=psutil.Process()
    def sample_memory():
        while not done.is_set():
            total=0
            for proc in [process,*process.children(recursive=True)]:
                try: total+=proc.memory_info().rss
                except (psutil.NoSuchProcess,psutil.AccessDenied): pass
            peak[0]=max(peak[0],total)
            done.wait(.01)
    monitor=threading.Thread(target=sample_memory,daemon=True); monitor.start()
    start=perf_counter(); error=False
    try: detections=run_profile(image,profile)
    except OcrError: detections=[]; error=True
    finally:
        elapsed=perf_counter()-start
        done.set(); monitor.join()
    return detections,elapsed,peak[0],error


def aggregate(records):
    by_kind={kind:dict(tp=0,fp=0,fn=0) for kind in KINDS}
    groups=defaultdict(lambda:dict(documents=0,tp=0,fp=0,fn=0,durations=[]))
    areas=dict(expected_pixels=0,covered_pixels=0,redacted_pixels=0,excess_pixels=0)
    for r in records:
        g=groups[r["group"]]; g["documents"]+=1; g["durations"].append(r["seconds"])
        for kind in KINDS:
            for key in ("tp","fp","fn"):
                by_kind[kind][key]+=r["counts"][kind][key]
                g[key]+=r["counts"][kind][key]
        for key in areas: areas[key]+=r["areas"][key]
    for key,g in groups.items():
        times=g.pop("durations")
        groups[key]={**g,**ratios({k:g[k] for k in ("tp","fp","fn")}),
                     "p50_seconds":percentile(times,.5),"p95_seconds":percentile(times,.95)}
    return dict(documents=len(records),overall=ratios({k:sum(v[k] for v in by_kind.values()) for k in ("tp","fp","fn")}),
                by_kind={k:ratios(v) for k,v in by_kind.items()},by_quality=dict(groups),
                geometry={**areas,"coverage":areas["covered_pixels"]/areas["expected_pixels"] if areas["expected_pixels"] else None,
                          "excess_fraction":areas["excess_pixels"]/areas["redacted_pixels"] if areas["redacted_pixels"] else None},
                p50_seconds=percentile([r["seconds"] for r in records],.5),
                p95_seconds=percentile([r["seconds"] for r in records],.95),
                sampled_peak_tree_rss_bytes=max(r["peak_rss"] for r in records),
                ocr_errors=sum(r["ocr_error"] for r in records),records=records)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--split",choices=["development","evaluation"],default="development")
    parser.add_argument("--profiles",nargs="+",default=["baseline",*PROFILES])
    parser.add_argument("--output",type=Path,default=ROOT/"artifacts/recall-development.json")
    args=parser.parse_args()
    os.environ["OMP_THREAD_LIMIT"]="1"
    samples=[s for s in verify_data() if s["split"]==args.split]
    if args.split=="evaluation":
        freeze=json.loads((DATA/"candidate-freeze.json").read_text())
        assert args.profiles==["baseline",freeze["profile"]],"Only frozen baseline/candidate comparison allowed"
        for path,digest in freeze["source_hashes"].items():
            assert sha256((ROOT/path).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==digest,path
        assert not args.output.exists(),"Independent results already exist; refusing repeated final tuning run"
        args.output.parent.mkdir(parents=True,exist_ok=True)
        # Durable opening marker: an interruption cannot silently become a fresh blind run.
        marker=DATA/"evaluation-opened.json"
        assert not marker.exists(),"Independent set already opened; only report/recover the recorded run"
        marker.write_text(json.dumps({"commit":subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                                      "profiles":args.profiles})+'\n')
    reports={p:[] for p in args.profiles}
    runtime=runtime_info()
    for i,sample in enumerate(samples):
        image=load_image((DATA/sample["path"]).read_bytes())
        # Alternate ordering to reduce systematic warm-cache / background-load bias.
        profiles=args.profiles if i%2==0 else list(reversed(args.profiles))
        for profile in profiles:
            found,elapsed,peak,error=measured(image,profile)
            counts,areas=score(sample["expected"],found)
            reports[profile].append(dict(id=sample["id"],group=sample["group"],counts=counts,areas=areas,
                                         seconds=elapsed,peak_rss=peak,ocr_error=error))
        if (i+1)%4==0: print(f"{args.split}: {i+1}/{len(samples)} documents",flush=True)
    result=dict(split=args.split,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                environment=dict(python=platform.python_version(),os=platform.platform(),cpu="Intel Core i7-13700H",
                                 logical_cpus=os.cpu_count(),ram_gib=round(psutil.virtual_memory().total/2**30,1),
                                 tesseract=runtime,OMP_THREAD_LIMIT="1",memory_method="10ms sampled process-tree RSS"),
                scoring="unchanged scripts.evaluate.score: same-kind union IoU>=0.5, one-to-one",
                manifest_sha256=json.loads((DATA/'lock.json').read_text())["manifest_sha256"],
                profiles={p:aggregate(v) for p,v in reports.items()})
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding="utf-8")
    for p,r in result['profiles'].items():
        print(p,json.dumps({**r['overall'],"coverage":r['geometry']['coverage'],"p95":r['p95_seconds']}),flush=True)


if __name__=="__main__": main()
