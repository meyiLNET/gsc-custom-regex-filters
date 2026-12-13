# GSC & GA4 Regex Filtreleri (RE2) — Türkçe Uyarlamalı

**[English Documentation (README.md)](./README.md)** | **[İnteraktif Regex Oluşturucu (`index.html`)](./index.html)** | **[JSON Veri Seti (`patterns.json`)](./patterns.json)**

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

Herhangi bir kurulum gerektirmeden `index.html` dosyasını tarayıcıda açarak:
- **Türkçe** ve **İngilizce** filtre setleri arasında geçiş yapabilir,
- Kendi **marka adınızı** ve **yıl aralığınızı** girerek regex’leri anlık özelleştirebilir,
- Tek tıkla kopyalayıp doğrudan GSC veya GA4’e yapıştırabilirsiniz.

---

## Geliştirici

**Mert Yıldız** — [meyil.net](https://meyil.net) (Teknik SEO, GEO, Saf PHP & WordPress Geliştirme, E-Ticaret).

[MIT Lisansı](./LICENSE) ile açık kaynak olarak sunulmaktadır.
