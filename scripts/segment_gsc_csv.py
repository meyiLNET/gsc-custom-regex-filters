#!/usr/bin/env python3
"""Segment exported Google Search Console (GSC) CSV files using RE2 regex filters.

Supports both English and Turkish GSC CSV exports (Queries.csv and Pages.csv),
uses Python 3 standard library only, and applies curated filters from patterns.json
plus optional brand/non-brand splits and custom RE2 patterns.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

# Allow importing validate_re2 from the same directory.
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from validate_re2 import find_re2_issues  # noqa: E402

REPO_ROOT = SCRIPT_DIR.parent
DEFAULT_PATTERNS_PATH = REPO_ROOT / "patterns.json"

# Column header aliases across English & Turkish GSC exports.
QUERY_COL_ALIASES = {"top queries", "query", "queries", "en popüler sorgular", "sorgular", "sorgu"}
PAGE_COL_ALIASES = {"top pages", "page", "pages", "url", "en popüler sayfalar", "sayfalar", "sayfa"}
CLICKS_COL_ALIASES = {"clicks", "tıklamalar", "tiklamalar"}
IMPR_COL_ALIASES = {"impressions", "gösterimler", "gosterimler"}
CTR_COL_ALIASES = {"ctr", "to"}
POS_COL_ALIASES = {"position", "konum", "ortalama konum"}

TR_FOLD_MAP = {
    "i": "[ıi]",
    "ı": "[ıi]",
    "I": "[ıi]",
    "İ": "[ıi]",
    "ş": "[şs]",
    "s": "[şs]",
    "Ş": "[şs]",
    "S": "[şs]",
    "ğ": "[ğg]",
    "g": "[ğg]",
    "Ğ": "[ğg]",
    "G": "[ğg]",
    "ç": "[çc]",
    "c": "[çc]",
    "Ç": "[çc]",
    "C": "[çc]",
    "ö": "[öo]",
    "o": "[öo]",
    "Ö": "[öo]",
    "O": "[öo]",
    "ü": "[üu]",
    "u": "[üu]",
    "Ü": "[üu]",
    "U": "[üu]",
}


def _ensure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass


def parse_number(raw: str) -> float:
    """Parse EN or TR formatted numeric strings (e.g. '1,234', '1.234', '3,45%', '12.4')."""
    text = (raw or "").strip().replace("%", "").replace("\u00a0", "").replace(" ", "")
    if not text or text == "-":
        return 0.0
    if "," in text and "." in text:
        # Decide decimal separator by whichever appears last.
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        parts = text.split(",")
        # Treat single comma with 3 trailing digits on large numbers as thousands separator only if needed;
        # GSC exports decimals like '12,4' or '3,5%' in Turkish locale.
        if len(parts) == 2 and len(parts[1]) != 3:
            text = text.replace(",", ".")
        elif len(parts) > 2:
            text = text.replace(",", "")
        else:
            text = text.replace(",", ".")
    elif "." in text:
        parts = text.split(".")
        if len(parts) > 2:
            text = text.replace(".", "")
    try:
        return float(text)
    except ValueError:
        return 0.0


def build_brand_regex(terms: list[str], lang: str) -> str:
    """Build a case-insensitive RE2 brand regex from comma-separated terms."""
    cleaned = [t.strip() for t in terms if t.strip()]
    escaped_terms: list[str] = []
    for term in cleaned:
        if lang == "tr":
            chars = []
            for ch in term:
                if ch == " ":
                    chars.append(" ")
                elif ch in TR_FOLD_MAP:
                    chars.append(TR_FOLD_MAP[ch])
                else:
                    chars.append(re.escape(ch))
            escaped_terms.append("".join(chars))
        else:
            escaped_terms.append(re.escape(term).replace(r"\ ", " "))
    return "(?i)(" + "|".join(escaped_terms) + ")"


def load_gsc_csv(csv_path: Path, forced_scope: str | None = None) -> tuple[str, list[dict[str, Any]]]:
    """Load GSC Queries.csv or Pages.csv and return (scope, normalized_rows)."""
    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        sample = fh.read(2048)
        fh.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(fh, dialect=dialect)
        if not reader.fieldnames:
            raise ValueError(f"CSV file {csv_path} has no header row.")

        col_map: dict[str, str] = {}
        detected_scope: str | None = None
        for field in reader.fieldnames:
            norm = field.strip().lower()
            if norm in QUERY_COL_ALIASES:
                col_map["item"] = field
                detected_scope = "query"
            elif norm in PAGE_COL_ALIASES:
                col_map["item"] = field
                detected_scope = "page"
            elif norm in CLICKS_COL_ALIASES:
                col_map["clicks"] = field
            elif norm in IMPR_COL_ALIASES:
                col_map["impressions"] = field
            elif norm in CTR_COL_ALIASES:
                col_map["ctr"] = field
            elif norm in POS_COL_ALIASES:
                col_map["position"] = field

        if "item" not in col_map:
            # Fallback to first column.
            col_map["item"] = reader.fieldnames[0]
            detected_scope = detected_scope or "query"

        scope = forced_scope or detected_scope or "query"
        rows: list[dict[str, Any]] = []
        for row in reader:
            item_val = (row.get(col_map["item"]) or "").strip()
            if not item_val:
                continue
            clicks = parse_number(row.get(col_map.get("clicks", ""), "0"))
            impressions = parse_number(row.get(col_map.get("impressions", ""), "0"))
            position = parse_number(row.get(col_map.get("position", ""), "0"))
            rows.append(
                {
                    "item": item_val,
                    "clicks": clicks,
                    "impressions": impressions,
                    "position": position,
                }
            )
        return scope, rows


def aggregate_rows(rows: list[dict[str, Any]], total_clicks: float, total_impressions: float, top_n: int) -> dict[str, Any]:
    clicks = sum(r["clicks"] for r in rows)
    impressions = sum(r["impressions"] for r in rows)
    ctr = (clicks / impressions * 100.0) if impressions > 0 else 0.0
    if impressions > 0:
        avg_pos = sum(r["position"] * r["impressions"] for r in rows) / impressions
    elif rows:
        avg_pos = sum(r["position"] for r in rows) / len(rows)
    else:
        avg_pos = 0.0

    top_rows = sorted(rows, key=lambda r: (r["clicks"], r["impressions"]), reverse=True)[:top_n]
    return {
        "rows": len(rows),
        "clicks": round(clicks, 2),
        "click_share_pct": round((clicks / total_clicks * 100.0) if total_clicks > 0 else 0.0, 2),
        "impressions": round(impressions, 2),
        "impression_share_pct": round((impressions / total_impressions * 100.0) if total_impressions > 0 else 0.0, 2),
        "ctr_pct": round(ctr, 2),
        "avg_position": round(avg_pos, 2),
        "top_items": [
            {
                "item": r["item"],
                "clicks": int(r["clicks"]) if r["clicks"].is_integer() else r["clicks"],
                "impressions": int(r["impressions"]) if r["impressions"].is_integer() else r["impressions"],
                "position": r["position"],
            }
            for r in top_rows
        ],
    }


def load_curated_filters(patterns_path: Path, scope: str, lang: str) -> list[dict[str, Any]]:
    data = json.loads(patterns_path.read_text(encoding="utf-8"))
    target_scope = "GSC Query" if scope == "query" else "GSC Page"
    selected = []
    for item in data.get("filters", []):
        if item.get("scope") != target_scope:
            continue
        # Skip placeholder filters (#12 Brand, #13 Exact match) unless explicitly supplied via --brand / --custom.
        if item.get("id") in (12, 13):
            continue
        if lang not in item:
            continue
        selected.append(
            {
                "id": item["id"],
                "name": item[lang]["title"],
                "pattern": item[lang]["pattern"],
                "invert": False,
            }
        )
    return selected


def run_segmentation(
    csv_path: Path,
    lang: str = "en",
    scope_override: str | None = None,
    brand_terms: list[str] | None = None,
    custom_filters: list[tuple[str, str]] | None = None,
    patterns_path: Path = DEFAULT_PATTERNS_PATH,
    top_n: int = 5,
) -> dict[str, Any]:
    scope, rows = load_gsc_csv(csv_path, forced_scope=scope_override)
    total_clicks = sum(r["clicks"] for r in rows)
    total_impressions = sum(r["impressions"] for r in rows)

    filters: list[dict[str, Any]] = []
    if brand_terms and scope == "query":
        brand_pat = build_brand_regex(brand_terms, lang=lang)
        filters.append({"id": "brand", "name": "Brand queries", "pattern": brand_pat, "invert": False})
        filters.append({"id": "non-brand", "name": "Non-brand queries", "pattern": brand_pat, "invert": True})

    filters.extend(load_curated_filters(patterns_path, scope=scope, lang=lang))

    for idx, (name, pat) in enumerate(custom_filters or [], start=1):
        re2_scope = "gsc-query" if scope == "query" else "gsc-page"
        errs, _ = find_re2_issues(pat, scope=re2_scope)
        if errs:
            raise ValueError(f"Custom filter '{name}' is not RE2-valid: {'; '.join(errs)}")
        filters.append({"id": f"custom-{idx}", "name": name, "pattern": pat, "invert": False})

    segments = []
    for flt in filters:
        compiled = re.compile(flt["pattern"])
        if flt["invert"]:
            matched = [r for r in rows if not compiled.search(r["item"])]
        else:
            matched = [r for r in rows if compiled.search(r["item"])]
        stats = aggregate_rows(matched, total_clicks, total_impressions, top_n=top_n)
        segments.append(
            {
                "id": flt["id"],
                "name": flt["name"],
                "pattern": flt["pattern"],
                "match_mode": "doesn't match" if flt["invert"] else "matches",
                **stats,
            }
        )

    return {
        "file": str(csv_path),
        "scope": scope,
        "lang": lang,
        "totals": {
            "rows": len(rows),
            "clicks": round(total_clicks, 2),
            "impressions": round(total_impressions, 2),
            "ctr_pct": round((total_clicks / total_impressions * 100.0) if total_impressions > 0 else 0.0, 2),
        },
        "segments": segments,
    }


def render_markdown(report: dict[str, Any]) -> str:
    totals = report["totals"]
    lines = [
        f"# GSC Segmentation Report ({report['scope'].upper()} | {report['lang'].upper()})",
        "",
        f"- **Source:** `{report['file']}`",
        f"- **Totals:** {totals['rows']} rows | {totals['clicks']:g} clicks | {totals['impressions']:g} impressions | {totals['ctr_pct']}% CTR",
        "",
        "## Segment Summary",
        "",
        "| Segment | Rows | Clicks | Click Share | Impressions | CTR | Avg Pos |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for seg in report["segments"]:
        lines.append(
            f"| {seg['name']} | {seg['rows']} | {seg['clicks']:g} | {seg['click_share_pct']}% | "
            f"{seg['impressions']:g} | {seg['ctr_pct']}% | {seg['avg_position']} |"
        )

    lines.append("")
    lines.append("## Top Matches by Segment")
    for seg in report["segments"]:
        if seg["rows"] == 0:
            continue
        lines.append("")
        lines.append(f"### {seg['name']} ({seg['match_mode']}: `{seg['pattern']}`)")
        for item in seg["top_items"]:
            lines.append(
                f"- `{item['item']}` — {item['clicks']} clicks, {item['impressions']} impr, pos {item['position']}"
            )
    return "\n".join(lines)


def main() -> int:
    _ensure_utf8_stdio()
    parser = argparse.ArgumentParser(
        description="Segment an exported GSC Queries.csv or Pages.csv using RE2 filters."
    )
    parser.add_argument("csv_path", type=Path, help="Path to exported GSC CSV file.")
    parser.add_argument("--lang", choices=["en", "tr"], default="en", help="Filter language (default: en).")
    parser.add_argument("--scope", choices=["query", "page"], help="Override auto-detected CSV scope.")
    parser.add_argument(
        "--brand",
        default="",
        help="Comma-separated brand terms & misspellings for Brand vs Non-Brand split.",
    )
    parser.add_argument(
        "--custom",
        action="append",
        default=[],
        help="Add a custom RE2 filter as 'Segment Name=PATTERN' (repeatable).",
    )
    parser.add_argument("--patterns", type=Path, default=DEFAULT_PATTERNS_PATH, help="Path to patterns.json.")
    parser.add_argument("--top", type=int, default=5, help="Top matching rows per segment (default: 5).")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format.")
    args = parser.parse_args()

    custom_pairs: list[tuple[str, str]] = []
    for raw in args.custom:
        if "=" not in raw:
            parser.error(f"--custom must be in 'Name=Pattern' format, got: {raw!r}")
        name, pat = raw.split("=", 1)
        custom_pairs.append((name.strip(), pat.strip()))

    brand_terms = [t.strip() for t in args.brand.split(",") if t.strip()] if args.brand else None

    report = run_segmentation(
        csv_path=args.csv_path,
        lang=args.lang,
        scope_override=args.scope,
        brand_terms=brand_terms,
        custom_filters=custom_pairs,
        patterns_path=args.patterns,
        top_n=args.top,
    )

    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
