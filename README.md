# GSC & GA4 Regex Filters (RE2) — EN & TR


**[Türkçe Dokümantasyon (README.tr.md)](./README.tr.md)** | **[Interactive Web Tool (Live)](https://meyilnet.github.io/gsc-custom-regex-filters/)** | **[Structured JSON (`patterns.json`)](./patterns.json)**


A practical, copy-paste collection of **RE2-compliant** regular expressions for **Google Search Console (GSC)** and **Google Analytics 4 (GA4)** — covering both **English** and **Turkish** search patterns (including Turkish suffix/character handling and sentence-final question structures).


Every pattern in this repository uses valid **RE2 syntax** so you can paste it directly into:
- **GSC:** `Performance → Search results → + Add filter → Query / Page → Custom (regex)`
- **GA4:** `Reports / Explorations → Filter → Session source / medium → matches regex`


> **Case-sensitivity note:** Google Search Console RE2 filters are case-sensitive by default. Patterns below include `(?i)` where needed so uppercase/lowercase variants are not missed.


---


## 1. Buyer & Search Intent Filters (GSC — Query)


| # | Purpose | RE2 Pattern |
|---|---|---|
| 1 | **Question queries (FAQ & AI Overviews)** | `(?i)^(who\|what\|where\|when\|why\|how\|can\|does\|is\|are)\b` |
| 2 | **Commercial & comparison intent** | `(?i)\b(best\|top\|vs\|versus\|alternative\|alternatives\|compare\|comparison\|review\|reviews)\b` |
| 3 | **Pricing, cost & discount intent** | `(?i)\b(price\|pricing\|cost\|cheap\|free\|discount\|coupon\|plan\|plans)\b` |
| 4 | **Tools, software & templates** | `(?i)\b(tool\|tools\|software\|app\|plugin\|extension\|template\|generator\|calculator)\b` |
| 5 | **Local buying intent** | `(?i)\b(near me\|agency\|consultant\|company\|services\|local\|in [a-z]+)\b` |
| 6 | **How-to & tutorial intent** | `(?i)\b(how to\|guide\|tutorial\|checklist\|playbook\|example\|examples\|steps)\b` |
| 7 | **Troubleshooting & error queries** | `(?i)\b(fix\|error\|issue\|not working\|broken\|slow\|problem\|solved)\b` |


---


## 2. Query Length, Freshness & Brand Splits (GSC — Query)


| # | Purpose | RE2 Pattern |
|---|---|---|
| 8 | **Long-tail queries (5+ words)** | `^(\S+\s+){4,}\S+$` |
| 9 | **Conversational / AI-style prompts (8+ words)** | `^(\S+\s+){7,}\S+$` |
| 10 | **Short head terms (1–2 words)** | `^\S+(\s+\S+)?$` |
| 11 | **Year-stamped queries (refresh targets)** | `\b202[4-7]\b` |
| 12 | **Brand & common misspellings** *(replace with your brand)* | `(?i)(yourbrand\|your brand\|yurbrand)` |
| 13 | **Exact-match single query** | `^exact target keyword$` |


> **Tip:** Apply pattern `#12` with **Doesn't match regex** to isolate pure non-brand organic traffic cleanly.


---


## 3. URL & Technical Leak Audits (GSC — Page)


| # | Purpose | RE2 Pattern |
|---|---|---|
| 14 | **Blog / guide subfolders** | `/(blog\|guides\|resources)/` |
| 15 | **Money / product / service pages** | `/(pricing\|features\|products\|solutions\|services)/` |
| 16 | **URL parameters leaking into Google's index** | `\?` |
| 17 | **Non-HTTPS URLs still getting impressions** | `^http://` |
| 18 | **Paginated archive URLs receiving impressions** | `(/page/[0-9]+\|[?&]page=[0-9]+)` |


---


## 4. GA4 AI Search (GEO) & Organic Channel Filters (Session Source)


| # | Purpose | RE2 Pattern |
|---|---|---|
| 19 | **AI search & assistant referrals (GEO)** | `(?i)(chatgpt\|openai\|perplexity\|claude\.ai\|copilot\.microsoft\|gemini\.google\|you\.com\|meta\.ai)` |
| 20 | **Search engine & AI referral comparison** | `(?i)(google\|bing\|duckduckgo\|yahoo\|ecosia\|brave\|perplexity\|chatgpt)` |


---


## Interactive Builder (`index.html`)


Use the **[Live Interactive Builder](https://meyilnet.github.io/gsc-custom-regex-filters/)** (or open `index.html` locally — zero build step, zero dependencies) to:
- Switch between **English** and **Turkish** filter sets,
- Customize your **brand name / misspellings** and **year range** dynamically,
- Filter by category or platform (`GSC Query`, `GSC Page`, `GA4`),
- Copy any RE2 expression in one click.


---


## Author


Maintained by **Mert Yıldız** — [meyil.net](https://meyil.net) (Technical SEO, GEO, PHP/WordPress Engineering & E-Commerce).
