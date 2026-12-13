#!/usr/bin/env python3
"""Validate Google Search Console (GSC) and GA4 regex patterns for RE2 compatibility.

Uses Python 3 standard library only. Checks for unsupported PCRE constructs,
GSC/GA4 character limits, empty alternations, and optional match test cases.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

GSC_MAX_CHARS = 4096
GSC_WARN_CHARS = 3500
GA4_WARN_CHARS = 500


def _ensure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass


def find_re2_issues(pattern: str, scope: str = "gsc-query") -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for a regex pattern under Google RE2 / GSC / GA4 rules."""
    errors: list[str] = []
    warnings: list[str] = []

    if not pattern:
        errors.append("Pattern is empty.")
        return errors, warnings

    length = len(pattern)
    if length > GSC_MAX_CHARS:
        errors.append(f"Pattern length ({length}) exceeds GSC limit of {GSC_MAX_CHARS} characters.")
    elif scope.startswith("gsc") and length > GSC_WARN_CHARS:
        warnings.append(f"Pattern length ({length}) is close to GSC's {GSC_MAX_CHARS}-character limit.")
    elif scope == "ga4" and length > GA4_WARN_CHARS:
        warnings.append(f"Pattern length ({length}) exceeds recommended GA4 UI length ({GA4_WARN_CHARS} chars).")

    # Scan outside character classes [...] and escaped literals.
    in_class = False
    i = 0
    n = len(pattern)
    while i < n:
        ch = pattern[i]

        if ch == "\\":
            if i + 1 >= n:
                errors.append("Trailing unescaped backslash at end of pattern.")
                break
            nxt = pattern[i + 1]
            if not in_class:
                if nxt in "123456789":
                    errors.append(
                        f"Backreference '\\{nxt}' at index {i} is not supported in RE2."
                    )
                elif nxt in ("K", "G", "R", "X", "N"):
                    errors.append(
                        f"PCRE escape '\\{nxt}' at index {i} is not supported in RE2."
                    )
            i += 2
            continue

        if ch == "[" and not in_class:
            in_class = True
            # Handle leading ']' or '^]' inside character class as literal.
            if i + 1 < n and pattern[i + 1] == "^":
                i += 2
            else:
                i += 1
            if i < n and pattern[i] == "]":
                i += 1
            continue

        if ch == "]" and in_class:
            in_class = False
            i += 1
            continue

        if not in_class:
            # Check unsupported group constructs.
            if ch == "(" and i + 1 < n and pattern[i + 1] == "?":
                tail = pattern[i:]
                if tail.startswith("(?="):
                    errors.append(
                        f"Positive lookahead '(?=...)' at index {i} is not supported in RE2."
                    )
                elif tail.startswith("(?!"):
                    errors.append(
                        f"Negative lookahead '(?!...)' at index {i} is not supported in RE2. "
                        "Use GSC's 'Doesn't match regex' filter instead."
                    )
                elif tail.startswith("(?<="):
                    errors.append(
                        f"Positive lookbehind '(?<=...)' at index {i} is not supported in RE2."
                    )
                elif tail.startswith("(?<!"):
                    errors.append(
                        f"Negative lookbehind '(?<!...)' at index {i} is not supported in RE2."
                    )
                elif tail.startswith("(?>"):
                    errors.append(
                        f"Atomic group '(?>...)' at index {i} is not supported in RE2. "
                        "Use '(?:...)' instead."
                    )
                elif tail.startswith("(?("):
                    errors.append(
                        f"Conditional group '(?(...)' at index {i} is not supported in RE2."
                    )
                elif tail.startswith("(?R") or tail.startswith("(?0"):
                    errors.append(
                        f"Recursive pattern at index {i} is not supported in RE2."
                    )

            # Check possessive quantifiers: *+, ++, ?+, }+
            if ch in ("*", "+", "?", "}") and i + 1 < n and pattern[i + 1] == "+":
                # Distinguish standalone '++' or '*+' / '?+' / '}+'
                errors.append(
                    f"Possessive quantifier '{ch}+' at index {i} is not supported in RE2."
                )

            # Check empty alternations: ||, (|, |)
            if ch == "|":
                prev_ch = pattern[i - 1] if i > 0 else ""
                next_ch = pattern[i + 1] if i + 1 < n else ""
                if i == 0 or i == n - 1 or prev_ch in ("|", "(") or next_ch in ("|", ")"):
                    errors.append(
                        f"Empty alternation around '|' at index {i} matches every string."
                    )

        i += 1

    # Check syntax compilation.
    try:
        re.compile(pattern)
    except re.error as exc:
        errors.append(f"Regex syntax error: {exc}")

    # Helpful soft warnings.
    if scope.startswith("gsc") and "(?i)" not in pattern and re.search(r"[A-Za-z]", pattern):
        warnings.append(
            "Pattern contains letters without '(?i)'. GSC regex filters are case-sensitive by default."
        )

    return errors, warnings


def validate_pattern(
    pattern: str,
    scope: str = "gsc-query",
    test_matches: list[str] | None = None,
    test_no_matches: list[str] | None = None,
) -> dict[str, Any]:
    """Validate a single RE2 pattern and optionally test sample strings."""
    errors, warnings = find_re2_issues(pattern, scope=scope)
    test_results: list[dict[str, Any]] = []
    tests_passed = True

    compiled = None
    if not errors:
        try:
            compiled = re.compile(pattern)
        except re.error as exc:
            errors.append(f"Regex compile failure: {exc}")

    if compiled is not None:
        for sample in test_matches or []:
            matched = bool(compiled.search(sample))
            if not matched:
                tests_passed = False
            test_results.append(
                {"input": sample, "expected": "match", "actual": "match" if matched else "no-match", "ok": matched}
            )
        for sample in test_no_matches or []:
            matched = bool(compiled.search(sample))
            ok = not matched
            if not ok:
                tests_passed = False
            test_results.append(
                {"input": sample, "expected": "no-match", "actual": "match" if matched else "no-match", "ok": ok}
            )

    return {
        "valid": len(errors) == 0 and tests_passed,
        "re2_ok": len(errors) == 0,
        "tests_ok": tests_passed,
        "length": len(pattern),
        "scope": scope,
        "errors": errors,
        "warnings": warnings,
        "tests": test_results,
    }


def validate_patterns_json(path: Path) -> dict[str, Any]:
    """Validate every EN and TR pattern in patterns.json."""
    data = json.loads(path.read_text(encoding="utf-8"))
    results = []
    all_valid = True

    for item in data.get("filters", []):
        raw_scope = str(item.get("scope", "GSC Query")).lower()
        scope = "ga4" if "ga4" in raw_scope else ("gsc-page" if "page" in raw_scope else "gsc-query")
        for lang in ("en", "tr"):
            if lang not in item:
                continue
            pattern = item[lang]["pattern"]
            res = validate_pattern(pattern, scope=scope)
            # Patterns without (?i) intentionally (e.g. URL paths, ^http://, \?) are fine as warnings only.
            if not res["re2_ok"]:
                all_valid = False
            results.append(
                {
                    "id": item.get("id"),
                    "lang": lang,
                    "title": item[lang].get("title"),
                    "scope": item.get("scope"),
                    "valid": res["re2_ok"],
                    "length": res["length"],
                    "errors": res["errors"],
                    "warnings": res["warnings"],
                }
            )

    return {"valid": all_valid, "total_checked": len(results), "results": results}


def main() -> int:
    _ensure_utf8_stdio()
    parser = argparse.ArgumentParser(
        description="Validate RE2 regex patterns for Google Search Console (GSC) and GA4."
    )
    parser.add_argument("pattern", nargs="?", help="RE2 regex pattern to validate.")
    parser.add_argument(
        "--scope",
        choices=["gsc-query", "gsc-page", "ga4"],
        default="gsc-query",
        help="Target platform scope (default: gsc-query).",
    )
    parser.add_argument(
        "--test-match",
        action="append",
        default=[],
        help="Sample string that MUST match the pattern (repeatable).",
    )
    parser.add_argument(
        "--test-no-match",
        action="append",
        default=[],
        help="Sample string that MUST NOT match the pattern (repeatable).",
    )
    parser.add_argument(
        "--check-patterns-json",
        type=Path,
        help="Validate all patterns inside a patterns.json file.",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output.")
    args = parser.parse_args()

    if args.check_patterns_json:
        summary = validate_patterns_json(args.check_patterns_json)
        if args.json:
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        else:
            failed = [r for r in summary["results"] if not r["valid"]]
            print(f"Checked {summary['total_checked']} patterns in {args.check_patterns_json}")
            if not failed:
                print("PASS: All patterns are RE2-valid.")
            else:
                print(f"FAIL: {len(failed)} pattern(s) failed RE2 validation:")
                for item in failed:
                    print(f"  - #{item['id']} [{item['lang']}] {item['title']}: {'; '.join(item['errors'])}")
        return 0 if summary["valid"] else 1

    if not args.pattern:
        parser.error("Provide a regex pattern or --check-patterns-json.")

    result = validate_pattern(
        args.pattern,
        scope=args.scope,
        test_matches=args.test_match,
        test_no_matches=args.test_no_match,
    )

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result["valid"] else "FAIL"
        print(f"{status} | RE2 valid: {result['re2_ok']} | Length: {result['length']}/{GSC_MAX_CHARS} | Scope: {result['scope']}")
        for err in result["errors"]:
            print(f"  [ERROR] {err}")
        for warn in result["warnings"]:
            print(f"  [WARN]  {warn}")
        for t in result["tests"]:
            mark = "OK" if t["ok"] else "FAIL"
            print(f"  [TEST:{mark}] expected={t['expected']} actual={t['actual']} input={t['input']!r}")

    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
