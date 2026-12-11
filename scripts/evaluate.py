"""Run real OCR on the fixed holdout; emit aggregate metrics, never OCR text."""
import argparse
from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
from time import perf_counter
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.detectors.pipeline import detect
from src.geometry import overlap_area, union_area
from src.image_io import load_image, sample_bytes, sample_manifest
from src.models import Box
from src.ocr import extract_tokens
from src.runtime import OcrError, runtime_info

THRESHOLD = .5
KINDS = ["tckn", "iban_tr", "phone_tr", "email"]


def score(expected, detections):
    counts = {kind: dict(tp=0, fp=0, fn=0) for kind in KINDS}
    pairs = []
    for i, truth in enumerate(expected):
        truth_boxes = [Box(**b) for b in truth["boxes"]]
        for j, detection in enumerate(detections):
            if truth["kind"] != detection.kind:
                continue
            predicted = list(detection.boxes)
            intersection = overlap_area(truth_boxes, predicted)
            union = union_area(truth_boxes + predicted)
            iou = intersection / union if union else 0
            if iou >= THRESHOLD:
                pairs.append((iou, i, j))
    used_truth, used_predictions = set(), set()
    # Fixed deterministic greedy matching, sorted by descending union IoU.
    for iou, i, j in sorted(pairs, key=lambda pair:(-pair[0],pair[1],pair[2])):
        if i not in used_truth and j not in used_predictions:
            used_truth.add(i)
            used_predictions.add(j)
            counts[expected[i]["kind"]]["tp"] += 1
    for i, truth in enumerate(expected):
        if i not in used_truth:
            counts[truth["kind"]]["fn"] += 1
    for j, detection in enumerate(detections):
        if j not in used_predictions:
            counts[detection.kind]["fp"] += 1
    truth_boxes = [Box(**box) for truth in expected for box in truth["boxes"]]
    predicted_boxes = [box for detection in detections for box in detection.boxes]
    overlap = overlap_area(truth_boxes, predicted_boxes)
    return counts, {"expected_pixels":union_area(truth_boxes), "covered_pixels":overlap,
                    "redacted_pixels":union_area(predicted_boxes),
                    "excess_pixels":union_area(predicted_boxes)-overlap}


def ratios(counts):
    tp, fp, fn = (counts[k] for k in ("tp","fp","fn"))
    return {**counts, "precision":tp/(tp+fp) if tp+fp else None,
            "recall":tp/(tp+fn) if tp+fn else None,
            "f1":2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None}


def percentile(values, fraction):
    if not values:
        return None
    values = sorted(values)
    index = (len(values)-1)*fraction
    low, high = int(index), min(int(index)+1,len(values)-1)
    return values[low]+(values[high]-values[low])*(index-low)


def percent(value):
    return "N/A" if value is None else f"{value*100:.2f}%"


def evaluate(output_dir: Path):
    runtime = runtime_info()
    samples = [s for s in sample_manifest() if s["split"] == "holdout"]
    totals = {kind:dict(tp=0,fp=0,fn=0) for kind in KINDS}
    geometry = dict(expected_pixels=0,covered_pixels=0,redacted_pixels=0,excess_pixels=0)
    groups = defaultdict(lambda:dict(documents=0,tp=0,fp=0,fn=0,ocr_errors=0,durations=[]))
    durations = []
    for sample in samples:
        image = load_image(sample_bytes(sample["sample_id"], public_only=False))
        start = perf_counter()
        group = groups[sample["variant"]]
        group["documents"] += 1
        try:
            detections = detect(extract_tokens(image), *image.size)
        except OcrError:
            detections = []
            group["ocr_errors"] += 1
        duration = perf_counter()-start
        durations.append(duration)
        group["durations"].append(duration)
        counts, areas = score(sample["expected"], detections)
        for kind in KINDS:
            for key in ("tp","fp","fn"):
                totals[kind][key] += counts[kind][key]
                group[key] += counts[kind][key]
        for key in geometry:
            geometry[key] += areas[key]
    for group in groups.values():
        elapsed = group.pop("durations")
        group["p50_seconds"], group["p95_seconds"] = percentile(elapsed,.5),percentile(elapsed,.95)
    commit = subprocess.check_output(["git","rev-parse","HEAD"], cwd=ROOT, text=True).strip()
    report = {"date":datetime.now(ZoneInfo("Europe/Istanbul")).isoformat(),
              "evaluated_commit":commit, "python":platform.python_version(),"platform":platform.system(),
              "tesseract":runtime["version"],"languages":["tur","eng"], "documents":len(samples),
              "split":"holdout", "iou_threshold":THRESHOLD,
              "matching":"same kind, descending union IoU, deterministic greedy one-to-one",
              "by_kind":{kind:ratios(counts) for kind,counts in totals.items()},
              "overall":ratios({key:sum(c[key] for c in totals.values()) for key in ("tp","fp","fn")}),
              "geometry":{**geometry,"coverage":geometry["covered_pixels"]/geometry["expected_pixels"] if geometry["expected_pixels"] else None,
                          "excess_fraction":geometry["excess_pixels"]/geometry["redacted_pixels"] if geometry["redacted_pixels"] else None},
              "p50_seconds":percentile(durations,.5),"p95_seconds":percentile(durations,.95),
              "groups":dict(groups)}
    output_dir.mkdir(parents=True,exist_ok=True)
    (output_dir/"evaluation.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    lines = ["# DocGuard — Gerçek OCR değerlendirmesi", "", "Küçük sentetik holdout sonuçlarıdır; gerçek belge performansı veya güvenlik garantisi değildir.", "",
             f"Tarih: {report['date']}. Ortam: {report['platform']} / Python {report['python']} / Tesseract {report['tesseract']} tur+eng.",
             f"Değerlendirilen commit: `{commit}`. {len(samples)} holdout belge; seed/split: DATA.md.", "",
             "Eşik önceden sabit: tür eşit ve kutuların union IoU değeri ≥ 0.5. IoU azalan sırada deterministik, bire bir greedy eşleme. Sıfır payda N/A; metrikler otomatik kutular içindir, insan düzeltmesi içermez.", "",
             "| Tür | TP | FP | FN | Precision | Recall | F1 |", "|---|---:|---:|---:|---:|---:|---:|"]
    for kind, values in [*report["by_kind"].items(),("Toplam",report["overall"])]:
        lines.append(f"| {kind} | {values['tp']} | {values['fp']} | {values['fn']} | {percent(values['precision'])} | {percent(values['recall'])} | {percent(values['f1'])} |")
    lines += ["",f"Beklenen hassas piksel kapsaması: **{percent(report['geometry']['coverage'])}**. Fazladan kapatılan alan / tüm kapatılan alan: **{percent(report['geometry']['excess_fraction'])}**.",
              "Kapsama, beklenen bölgeler ile otomatik sansür kutularının piksel kesişimi / beklenen alan union'ıdır. Padding ve OCR tokenının tamamının kapatılması fazla alan oluşturabilir.",
              f"Analiz süresi p50: {report['p50_seconds']:.3f} sn; p95: {report['p95_seconds']:.3f} sn. Süreler bu makineye özeldir.", "",
              "| Kalite grubu | Belge | TP | FP | FN | OCR hatası | p50 sn | p95 sn |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, group in sorted(groups.items()):
        lines.append(f"| {name} | {group['documents']} | {group['tp']} | {group['fp']} | {group['fn']} | {group['ocr_errors']} | {group['p50_seconds']:.3f} | {group['p95_seconds']:.3f} |")
    lines += ["", "## Bilinen sınırlar", "", "EXIF bilgisi olmayan 90° dönük metin ve satır sonuna bölünmüş e-posta otomatik olarak birleştirilmez. OCR karakter hataları ek yanlış negatiflere neden olabilir. Rapordaki FN değerleri gizlenmez. Her belgeyi elle incelemek ve kaçırılan alanları kapatmak zorunludur. Release öncesinde bu sınırlamalar kullanıcıya görünür olmalıdır.", "", "Birim testlerinin geçmesi bu precision/recall değerlerinden ayrıdır. Uzak CI sonucu IMPLEMENTATION-STATUS.md içinde izlenir. Ham OCR metni, kişi/hesap değeri veya kullanıcı belgesi rapora yazılmaz."]
    (output_dir/"EVALUATION.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps({"documents":report["documents"],"overall":report["overall"],"coverage":report["geometry"]["coverage"],"ocr_errors":sum(g["ocr_errors"] for g in groups.values())}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir",type=Path,default=ROOT/"docs")
    evaluate(parser.parse_args().output_dir)
