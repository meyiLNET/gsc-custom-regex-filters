---
name: gsc-regex-filters
description: Generate, validate, debug, and apply RE2-compliant regular expressions for Google Search Console (GSC) and Google Analytics 4 (GA4) in English and Turkish. Use when the user asks to create GSC/GA4 regex filters, fix "Invalid regex" errors in Search Console, split brand vs non-brand traffic, isolate question/commercial/AI Overviews queries, audit URL leaks (parameters, HTTP, pagination), track AI referrals (GEO) in GA4, or segment exported GSC Queries.csv / Pages.csv files.
license: MIT
metadata:
  author: Mert Yıldız (meyiLNET)
  url: https://meyil.net
  repository: https://github.com/meyiLNET/gsc-custom-regex-filters
  version: "1.1.0"
---

# GSC & GA4 Regex Filters (RE2) — Agent Skill

Generate, validate, debug, and apply **RE2-compliant** regular expressions for **Google Search Console (GSC)** and **Google Analytics 4 (GA4)** across **English (`en`)** and **Turkish (`tr`)** datasets.

All curated base patterns live in `patterns.json` (20 filters across `GSC Query`, `GSC Page`, and `GA4 Session Source`). Read `references/re2-pitfalls.md` whenever customizing complex patterns, debugging GSC regex errors, or handling Turkish queries.

## Operating Modes

Choose the mode that matches what the user provided — never require external MCP servers or browser login to work:

### Mode 1: Generate, Customize, or Debug Regex (Default — Zero Dependencies)
Use when the user asks for custom GSC/GA4 regex filters or wants to fix a broken regex.
1. Identify the **target scope** (`GSC Query`, `GSC Page`, or `GA4 Session Source`), **language** (`en` or `tr`), and any **custom terms** (brand names, common misspellings, product categories, URL folders, year ranges).
2. Check `patterns.json` first and adapt an existing curated pattern when applicable instead of writing from scratch.
3. Apply strict RE2 and language rules from `references/re2-pitfalls.md`:
   - Never use PCRE-only syntax (`(?=...)`, `(?!...)`, `(?<=...)`, `(?<!...)`, `\1` backreferences, atomic groups, possessive quantifiers).
   - Keep total pattern length within **4,096 characters** (GSC limit) and prefer concise expressions for GA4.
   - Prefix `(?i)` for case-insensitive matching unless the user explicitly requires case sensitivity.
   - For **Turkish (`tr`)**, use character pairs (`[ıi]`, `[şs]`, `[ğg]`, `[çc]`, `[öo]`, `[üu]`), avoid trailing `\b` on agglutinative stems, and do not anchor question words to `^`.
4. **Always validate** the final pattern with `scripts/validate_re2.py` (Python 3 standard library only):
   ```bash
   python scripts/validate_re2.py "<pattern>" --scope gsc-query --test-match "sample1" --test-no-match "sample2"
   ```
5. Present the output clearly:
   - Exact copy-paste RE2 pattern in a code block
   - Exact UI path (`Performance → Search results → + Add filter → Query/Page → Custom (regex)` or `GA4 Reports/Explorations → Filter → matches regex`)
   - Whether to choose **Matches regex** or **Doesn't match regex** (e.g., brand exclusion for non-brand traffic)
   - Validation status (character count, RE2 compliance, sample test results)

### Mode 2: Segment Exported GSC CSV Files (Local Analysis — No API Required)
Use when the user supplies a `Queries.csv` or `Pages.csv` exported from Google Search Console.
1. Run `scripts/segment_gsc_csv.py` (Python 3 standard library only — supports both English and Turkish GSC CSV column headers):
   ```bash
   python scripts/segment_gsc_csv.py path/to/Queries.csv --lang tr --brand "meyilnet,meyil net,meyil"
   ```
   Optional flags:
   - `--scope query|page` (auto-detected from CSV headers if omitted)
   - `--lang en|tr` (default: `en`)
   - `--brand "term1,term2"` (adds Brand vs Non-Brand click/impression split)
   - `--custom "Segment Name=<RE2_PATTERN>"` (repeatable; adds custom RE2 segments)
   - `--top 5` (number of top matching rows shown per segment)
   - `--format markdown|json` (default: `markdown`)
2. Summarize the output into actionable SEO priorities:
   - Brand vs Non-Brand share (if brand terms were provided)
   - Highest-impression / lowest-CTR opportunities in Question, Commercial, and Long-tail segments
   - Technical URL leaks (`?` parameters, `http://`, pagination) when analyzing `Pages.csv`
   - Ready-to-paste GSC filters for the top 2–3 segments the user should monitor next

### Mode 3: Live GSC Data via MCP (Optional)
- If the user's environment already has a **Google Search Console MCP server** configured and authenticated, offer to query live Search Analytics data through that MCP tool and apply the same validated RE2 filters.
- Do **not** instruct the user to scrape the live GSC web UI via browser automation as a primary workflow; prefer CSV export (Mode 2) or official GSC API/MCP (Mode 3).

## Output Rules
- Never return an unvalidated regex when Python is available to run `scripts/validate_re2.py`.
- If a user's existing regex fails in GSC, identify the exact unsupported construct (e.g., negative lookahead `(?!...)`) and explain the RE2-safe alternative (such as using **Doesn't match regex** in GSC instead of negative lookahead).
- Keep explanations concise and practical; show exact copy-paste patterns without unnecessary boilerplate.
