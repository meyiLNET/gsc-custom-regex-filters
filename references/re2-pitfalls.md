# RE2 Pitfalls & Language Rules for GSC / GA4

Google Search Console (GSC) and Google Analytics 4 (GA4) evaluate custom regex filters with **Google RE2**, not PCRE or JavaScript `RegExp`.

## 1. Unsupported PCRE Constructs (Cause "Invalid regex" in GSC)

| Unsupported Syntax | Example | RE2-Safe Alternative |
|---|---|---|
| Negative lookahead | `^(?!.*brand).*$` | Match `(?i)(brand)` with GSC's **Doesn't match regex** filter |
| Positive lookahead | `(?=.*seo)(?=.*tool)` | Combine ordered variants `(?i)(seo.*tool\|tool.*seo)` or filter in two steps |
| Lookbehind | `(?<=/)blog` | Match with a plain prefix `/blog` |
| Backreferences | `(\w+)\s+\1` | Not supported in RE2; use local CSV post-processing if needed |
| Possessive quantifiers | `a++`, `a*+`, `a?+` | Use standard quantifiers `a+`, `a*`, `a?` |
| Atomic groups | `(?>abc\|ab)` | Use non-capturing groups `(?:abc\|ab)` |
| Octal escapes | `\012` | Use hex escapes `\x0a` or literal characters |

## 2. GSC & GA4 Operational Limits

- **GSC character limit:** Maximum **4,096 characters** per custom regex filter. Keep generated patterns comfortably under 4,096 chars (warn above 3,500 chars).
- **GA4 practical limit:** Keep exploration/report regex filters short (ideally under **500 characters**) to avoid UI truncation or slow query evaluation.
- **Default case sensitivity:** GSC RE2 filters are **case-sensitive** by default. Always include `(?i)` at the start unless exact case matching is explicitly required.
- **Partial vs full match:**
  - GSC **Custom (regex)** performs a **partial match** by default (like `search()`). Use `^...$` only when you want an exact full-string match.
  - GA4 **matches regex** performs a **full match** in standard reports unless you wrap with `.*` (`.*pattern.*`), whereas **matches partial regex** matches substrings. Always note which GA4 operator to pick!

## 3. Turkish (`tr`) Search Query Rules

Direct translations of English SEO regexes miss a large share of Turkish queries:

1. **Sentence-final & mid-sentence questions:** Unlike English (`^(who|what|how)\b`), Turkish question markers (`nedir`, `nasıl`, `kaç tl`, `mıdır`) frequently appear at the **end or middle** of the query. Do **not** anchor them with `^`.
2. **Agglutinative suffixes:** Do **not** append `\b` after Turkish roots like `fiyat`, `indirim`, `eklenti`, `çözüm`. Users search `fiyatı`, `fiyatları`, `indirimli`, `çözümü` — a trailing `\b` drops all inflected forms.
3. **Diacritic & keyboard folding (`İ/ı/I/i`, `ş/s`, `ğ/g`, `ç/c`, `ö/o`, `ü/u`):** Turkish searchers frequently type ASCII equivalents (`nasil`, `fiyat`, `cozum`, `ucretsiz`). Use explicit character classes:
   - `ı` / `i` → `[ıi]` (also protects against RE2 `(?i)` ASCII-centric case folding on Turkish dotted/dotless `I`)
   - `ş` / `s` → `[şs]`
   - `ğ` / `g` → `[ğg]`
   - `ç` / `c` → `[çc]`
   - `ö` / `o` → `[öo]`
   - `ü` / `u` → `[üu]`
4. **Word boundaries on short ASCII tokens:** Keep `\b` only around short ASCII abbreviations like `\bvs\b` so it does not match inside unrelated words (`csv`, `avs`).

## 4. Common Escaping Mistakes

- Literal `?` in URL parameter audits must be escaped as `\?`.
- Literal `.` in domains (`claude.ai`, `meyil.net`) must be escaped as `\.`.
- Unescaped empty alternatives like `(foo||bar)` or trailing pipe `(foo|bar|)` match **every** row — always reject empty alternatives.
