# GSC & GA4 Regex Filtreleri (RE2) — Türkçe Uyarlamalı


**[English Documentation (README.md)](./README.md)** | **[Canlı İnteraktif Araç](https://meyilnet.github.io/gsc-custom-regex-filters/)** | **[AI Agent Skill (`SKILL.md`)](./SKILL.md)** | **[JSON Veri Seti (`patterns.json`)](./patterns.json)**


**Google Search Console (GSC)** ve **Google Analytics 4 (GA4)** için kopyala-yapıştır kullanıma hazır, **RE2 uyumlu** düzenli ifade (regex) koleksiyonu.


İngilizce kaynaklardaki regex listeleri Türkçeye doğrudan çevrildiğinde eksik sonuç verir:
- İngilizcede soru kelimeleri cümle başında (`^(who|what|...)`) gelirken Türkçede (*nedir, nasıl, kaç TL*) çoğunlukla **cümle sonunda veya ortasında** yer alır.
- Türkçe eklemeli bir dil olduğu için kelimenin sonuna `\b` koymak (*fiyat → fiyatı, fiyatları*) gerçek sorguların çoğunu kaçırmaya yol açar.
- Kullanıcılar Türkçe karakterleri (*ı/i, ş/s, ğ/g, ç/c, ö/o, ü/u*) aramalarda sıkça birbirinin yerine yazar.


Aşağıdaki tüm kurallar bu farklara göre **Türkçeye özel** uyarlanmıştır ve geçerli **RE2** sözdizimindedir.


**Nereye yapıştırılır?**
- **GSC:** `Performans → Arama sonuçları → + Filtre ekle → Sorgu / Sayfa → Özel (regex)`
- **GA4:** `Raporlar / Keşifler → Filtre → Oturum kaynağı → normal ifadeyle eşleşiyor`


> **Not:** GSC regex filtreleri varsayılan olarak büyük/küçük harfe duyarlıdır. Bu nedenle aşağıdaki desenlerin başında `(?i)` bulunur.


---


## 1. Arama ve Satın Alma Niyeti Filtreleri (GSC — Sorgu)


| # | Amaç | RE2 Deseni |
|---|---|---|
| 1 | **Soru sorguları (SSS ve AI Overview hedefleri)** | `(?i)(nedir\|nas[ıi]l\|neden\|ne zaman\|nerede\|hangisi\|ka[çc] tl\|m[ıi]d[ıi]r)` |
| 2 | **Satın alma ve karşılaştırma niyeti** | `(?i)(en iyi\|kar[şs][ıi]la[şs]t[ıi]rma\|alternatif\|yorumlar\|tavsiye\|\bvs\b)` |
| 3 | **Fiyat, indirim ve kampanya aramaları** | `(?i)(fiyat\|[üu]cret\|ucuz\|indirim\|kupon\|kampanya\|[üu]cretsiz)` |
| 4 | **Araç, eklenti, yazılım ve şablon aramaları** | `(?i)(ara[çc]\|yaz[ıi]l[ıi]m\|uygulama\|eklenti\|tema\|[şs]ablon\|olu[şs]turucu\|hesaplama)` |
| 5 | **Yerel hizmet ve ajans niyeti** | `(?i)(yak[ıi]n[ıi]mda\|ajans\|dan[ıi][şs]man\|firma\|hizmetleri\|servis\|ustas[ıi])` |
| 6 | **Nasıl yapılır ve rehber aramaları** | `(?i)(nas[ıi]l yap[ıi]l[ıi]r\|rehber\|e[ğg]itim\|[öo]rnek\|ad[ıi]m ad[ıi]m\|kurulum)` |
| 7 | **Sorun giderme ve hata aramaları** | `(?i)(hata\|sorun\|[çc][öo]z[üu]m\|[çc]al[ıi][şs]m[ıi]yor\|yava[şs]\|bozuk\|d[üu]zeltme)` |


---


## 2. Sorgu Uzunluğu, Güncellik ve Marka Ayrımı (GSC — Sorgu)


| # | Amaç | RE2 Deseni |
|---|---|---|
| 8 | **Uzun kuyruklu sorgular (5+ kelime)** | `^(\S+\s+){4,}\S+$` |
| 9 | **Konuşma dili / yapay zekâ tarzı sorgular (8+ kelime)** | `^(\S+\s+){7,}\S+$` |
| 10 | **Kısa ana terimler (1–2 kelime)** | `^\S+(\s+\S+)?$` |
| 11 | **Yıl içeren sorgular (içerik güncelleme fırsatları)** | `\b202[4-7]\b` |
| 12 | **Marka ve yaygın yazım hataları** *(kendi markanızla değiştirin)* | `(?i)(markaniz\|marka ad[ıi]\|markan[ıi]z)` |
| 13 | **Tam eşleşen tek sorgu kontrolü** | `^hedef anahtar kelime$` |


> **İpucu:** 12 numaralı deseni **Regex ile eşleşmeyen** seçeneğiyle kullanarak saf marka dışı (non-brand) organik trafiği net biçimde ayırabilirsiniz.


---


## 3. URL ve Teknik İndeks Sızıntısı Denetimi (GSC — Sayfa)


| # | Amaç | RE2 Deseni |
|---|---|---|
| 14 | **Blog ve rehber klasörlerini ayırma** | `/(blog\|rehber\|makale\|kaynaklar)/` |
| 15 | **Hizmet, ürün ve fiyat sayfalarını ayırma** | `/(fiyat\|urun\|[üu]r[üu]n\|hizmet\|cozum\|[çc][öo]z[üu]m)/` |
| 16 | **İndekse sızan URL parametrelerini yakalama** | `\?` |
| 17 | **Hâlâ gösterim alan HTTP (HTTPS dışı) URL’ler** | `^http://` |
| 18 | **Gösterim alan sayfalama / arşiv URL’leri** | `(/page/[0-9]+\|/sayfa/[0-9]+\|[?&](page\|sf\|sayfa)=[0-9]+)` |


---


## 4. GA4 Yapay Zekâ (GEO) ve Arama Kanalı Filtreleri (Oturum Kaynağı)


| # | Amaç | RE2 Deseni |
|---|---|---|
| 19 | **Yapay zekâ arama ve asistan trafikleri (GEO)** | `(?i)(chatgpt\|openai\|perplexity\|claude\.ai\|copilot\.microsoft\|gemini\.google\|you\.com\|meta\.ai)` |
| 20 | **Klasik arama motorları ve AI kaynak karşılaştırması** | `(?i)(google\|bing\|yandex\|duckduckgo\|yahoo\|brave\|perplexity\|chatgpt)` |


---


## İnteraktif Araç (`index.html`)


**[Canlı İnteraktif Aracı](https://meyilnet.github.io/gsc-custom-regex-filters/)** kullanarak (veya `index.html` dosyasını yerelde açarak):
- **Türkçe** ve **İngilizce** filtre setleri arasında geçiş yapabilir,
- Marka adınızı / yazım hatalarını ve yıl aralığını anlık özelleştirebilir,
- Kategoriye veya platforma (`GSC Query`, `GSC Page`, `GA4`) göre filtreleyebilir,
- Tek tıkla RE2 desenini kopyalayabilirsiniz.


---


## Yapay Zekâ Ajan Skill'i Olarak Kullanım (`SKILL.md`)


Bu repo **Claude Code**, **Antigravity**, **Cursor** ve **Codex** ile doğrudan çalışacak şekilde **Agent Skill** olarak paketlenmiştir; harici kütüphane veya API gerektirmez (yalnızca Python 3 standart kütüphanesi).

### Kurulum
```bash
npx skills add meyiLNET/gsc-custom-regex-filters
```
Alternatif olarak bu repoyu ajanınızın skill klasörüne (`~/.claude/skills/gsc-regex-filters` veya `~/.gemini/config/skills/gsc-regex-filters`) kopyalayabilirsiniz.

### Skill Neler Yapar?
1. **RE2 Filtre Üretimi ve Hata Ayıklama (Tek Başına):** Markanıza, dilinize (TR/EN) ve URL yapınıza özel GSC/GA4 regex'leri üretir; RE2'de geçersiz PCRE yapılarını (lookahead, backreference, boş alternatifler) ve 4.096 karakter sınırını doğrular.
2. **Yerel GSC CSV Segmentasyonu (API/MCP Gerekmez):** Search Console'dan indirdiğiniz `Queries.csv` veya `Pages.csv` dosyalarını (Türkçe ve İngilizce başlıkları otomatik tanır) `patterns.json` kuralları ve Marka/Marka Dışı ayrımıyla doğrudan raporlar.
3. **Opsiyonel Canlı GSC MCP Desteği:** Ortamınızda kurulu bir Search Console MCP sunucusu varsa aynı doğrulanmış RE2 filtrelerini canlı veriye uygulayabilir.

### Ajanınıza Verebileceğiniz Örnek Komutlar
- *"Markam `meyiLNET` için marka dışı ticari niyet ve soru sorgusu GSC regex'i üret, RE2 açısından doğrula."*
- *"Search Console'da `^(?!.*marka).*$` neden geçersiz regex hatası veriyor? RE2'ye uyumlu düzelt."*
- *"İndirdiğim `Queries.csv` dosyasını Marka / Marka Dışı olarak ayırıp en yüksek gösterimli soru sorgularını raporla."*
- *"`Pages.csv` dosyamda URL parametresi, HTTP ve sayfalama sızıntılarını tara."*

### Doğrudan CLI Kullanımı
```bash
# Bir regex desenini RE2 uyumu ve örnek sorgularla doğrula
python scripts/validate_re2.py "(?i)(nedir|nas[ıi]l|fiyat)" --scope gsc-query --test-match "wordpress seo nasil yapilir"

# patterns.json içindeki tüm 40 EN/TR deseni doğrula
python scripts/validate_re2.py --check-patterns-json patterns.json

# Dışa aktarılan GSC Queries.csv veya Pages.csv dosyasını segmentle
python scripts/segment_gsc_csv.py Queries.csv --lang tr --brand "markaniz,marka adiniz"
```

### Repo Yapısı
```text
gsc-custom-regex-filters/
├── SKILL.md                   # Agent Skill talimatları ve 3 katmanlı iş akışı
├── references/re2-pitfalls.md # RE2 sınırları, PCRE tuzakları ve Türkçe sorgu kuralları
├── scripts/validate_re2.py    # Sıfır bağımlılıklı RE2 doğrulayıcı ve test aracı
├── scripts/segment_gsc_csv.py # Yerel GSC Queries.csv / Pages.csv segmentasyon aracı (EN & TR)
├── patterns.json              # 20 adet EN & TR RE2 deseni (tek veri kaynağı)
├── index.html                 # İnteraktif web aracı (GitHub Pages)
├── README.md                  # İngilizce dokümantasyon
└── README.tr.md               # Türkçe dokümantasyon
```


---


## Yazar


**Mert Yıldız** — [meyil.net](https://meyil.net) (Teknik SEO, GEO, PHP/WordPress Geliştirme ve E-Ticaret).
