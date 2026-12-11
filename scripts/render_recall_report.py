"""Render verified aggregate benchmark numbers without inventing target success."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def pct(value): return "N/A" if value is None else f"{100*value:.2f}%"


def render(path):
    report=json.loads(path.read_text(encoding="utf-8"))
    lines=["# DocGuard — independent recall benchmark", "",
           "Synthetic-only results; not a real-document performance or safety guarantee.", "",
           f"Dataset: {report['split']}; same-kind union IoU >= 0.5, unchanged one-to-one scoring.",
           f"Commit: `{report['commit']}`. Manifest: `{report['manifest_sha256']}`.","",
           "Environment: "+json.dumps(report['environment'],ensure_ascii=False),"",
           "| Pipeline | Documents | TP | FP | FN | Precision | Recall | F1 | Pixel coverage | Excess fraction | P50 s | P95 s | Sampled peak tree RSS MiB |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name,r in report['profiles'].items():
        v=r['overall']; g=r['geometry']
        lines.append(f"| {name} | {r['documents']} | {v['tp']} | {v['fp']} | {v['fn']} | {pct(v['precision'])} | {pct(v['recall'])} | {pct(v['f1'])} | {pct(g['coverage'])} | {pct(g['excess_fraction'])} | {r['p50_seconds']:.3f} | {r['p95_seconds']:.3f} | {r['sampled_peak_tree_rss_bytes']/2**20:.1f} |")
    for name,r in report['profiles'].items():
        lines += ["",f"## {name} by data type","","| Kind | TP | FP | FN | Precision | Recall | F1 |","|---|---:|---:|---:|---:|---:|---:|"]
        for kind,v in r['by_kind'].items():
            lines.append(f"| {kind} | {v['tp']} | {v['fp']} | {v['fn']} | {pct(v['precision'])} | {pct(v['recall'])} | {pct(v['f1'])} |")
        lines += ["",f"## {name} by quality","","| Quality | Documents | TP | FP | FN | Precision | Recall | F1 | P95 s |","|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for group,v in r['by_quality'].items():
            lines.append(f"| {group} | {v['documents']} | {v['tp']} | {v['fp']} | {v['fn']} | {pct(v['precision'])} | {pct(v['recall'])} | {pct(v['f1'])} | {v['p95_seconds']:.3f} |")
    lines += ["","## Limitations","",
              "A single generated font family and limited document families do not establish generalization to real documents. Development and evaluation families were separated and locked before tuning. The final set is used once after candidate freeze; no post-test retuning. All false positives/negatives are reported, including negative documents.","",
              "Latency includes runtime validation and all chosen OCR passes; excludes file decode/UI/export and Python startup. Both pipelines share the documented reference environment and OMP_THREAD_LIMIT=1. RSS is Python+Tesseract process-tree memory sampled every10ms; spikes between samples may be missed. These measurements do not promise Cloud latency.","",
              "Coverage is expected-pixel intersection / expected union; excess fraction is excess / predicted union. Every box still requires human review. Targets are recall95% (ideal98%), precision/F195%, coverage98%, P95<=3s; failures are not relabeled as success."]
    path.with_suffix('.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


if __name__=='__main__':
    import sys
    render(Path(sys.argv[1]))
