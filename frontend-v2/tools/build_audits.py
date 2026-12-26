#!/usr/bin/env python3
"""Copy promise-tracking audit JSONs into the frontend data dir.

Source:  ~/workspace/stock-judging/promise-tracking/audits/<slug>.json
Target:  <repo>/frontend-v2/data/audits/<slug>.json

Files are copied verbatim (no mutation). The company page shows each run's own
score_10. Re-run whenever new audits land.

It also writes data/audits-index.json for both site copies (frontend-v2/ and
docs/), from the audits each one holds. A run that isn't in the index doesn't
show in the site's list. After copying files by hand, run:

    python3 frontend-v2/tools/build_audits.py --index-only
"""
import json
import shutil
import sys
from pathlib import Path

AUDITS_SRC = Path.home() / "workspace/stock-judging/promise-tracking/audits"
REPO = Path(__file__).resolve().parents[2]
DST = REPO / "frontend-v2" / "data" / "audits"

# Names for runs that carry only a ticker and aren't on the leaderboard.
NAMES = {
    "ADANIENT": "Adani Enterprises", "ADANIGREEN": "Adani Green Energy", "ADANIPOWER": "Adani Power",
    "ASIANENE": "Asian Energy Services", "AUBANK": "AU Small Finance Bank", "AUROPHARMA": "Aurobindo Pharma",
    "DCAL": "Dishman Carbogen Amcis", "HDFCLIFE": "HDFC Life Insurance", "KALYANKJIL": "Kalyan Jewellers India",
    "LICHSGFIN": "LIC Housing Finance", "MFSL": "Max Financial Services", "MOTHERSON": "Samvardhana Motherson",
    "NEULANDLAB": "Neuland Laboratories", "PREMIERENE": "Premier Energies", "RBLBANK": "RBL Bank",
    "TAALTECH": "TAAL Tech", "TATACOMM": "Tata Communications", "XPROINDIA": "Xpro India",
    "ZOTA": "Zota Health Care", "ZYDUSLIFE": "Zydus Lifesciences",
}


def score(audit: dict):
    """The run's own score_10, else the same sum as auditScore() in js/data.js."""
    if audit.get("score_10") is not None:
        return float(audit["score_10"])
    num = den = 0
    for i, q in enumerate(audit["quarters"]):
        if q.get("grade") is not None:
            w = max(1, 8 - i)
            num += float(q["grade"]) * w
            den += w
    return round(num / (2 * den) * 10 + 1e-9, 1) if den else None


def write_index(data_dir: Path) -> int:
    board = REPO / "docs" / "leaderboard.json"
    listed = {c["symbol"]: c["name"] for c in json.loads(board.read_text(encoding="utf-8"))["companies"]}
    runs = []
    for f in sorted((data_dir / "audits").glob("*.json")):
        a = json.loads(f.read_text(encoding="utf-8"))
        symbol = a["ticker"].split(" ")[0]
        name = listed.get(symbol) or a.get("company") or NAMES.get(symbol) or symbol
        runs.append({"symbol": symbol, "name": name.split(" (formerly")[0], "file": f.name,
                     "score": score(a), "graded": sum(q.get("grade") is not None for q in a["quarters"]),
                     "review_date": a.get("review_date")})
    runs.sort(key=lambda r: r["name"].lower())
    out = {"runs": runs}
    (data_dir / "audits-index.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return len(runs)


def main() -> int:
    if "--index-only" not in sys.argv and copy_audits():
        return 1
    for site in ("frontend-v2", "docs"):
        print(f"{site}: {write_index(REPO / site / 'data')} runs in the index")
    return 0


def copy_audits() -> int:
    if not AUDITS_SRC.is_dir():
        print(f"source dir missing: {AUDITS_SRC}", file=sys.stderr)
        return 1
    DST.mkdir(parents=True, exist_ok=True)
    copied = 0
    for src in sorted(AUDITS_SRC.glob("*.json")):
        # validate it parses before copying
        try:
            with open(src, encoding="utf-8") as f:
                d = json.load(f)
            assert isinstance(d.get("quarters"), list), "quarters must be a list"
        except Exception as e:  # noqa: BLE001
            print(f"SKIP {src.name}: {e}", file=sys.stderr)
            continue
        shutil.copy2(src, DST / src.name)
        copied += 1
    print(f"copied {copied} audit file(s) -> {DST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
