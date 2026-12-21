# OpenCivil v0.2.1-alpha — Türkçe başlangıç rehberi

Karayolu ve altyapı projelerine yönelik açık kaynaklı, çevrimdışı öncelikli mühendislik ve proje kontrol aracı.

**Geliştirme önizlemesidir. Gerçek hakediş, tasarım veya sözleşme onayı için kullanılmamalıdır.**

## Mevcut modüller

- Donatı ağırlığı, beton hacmi, asfalt tonajı ve basit nakliye hesabı.
- Poz ve fiyat versiyonları, rayiç kütüphanesi ve kayıtlı birim fiyat analizleri.
- Mukayeseli keşif, katsayı toplu düzenleme önizlemesi ve TSV raporu.
- Türkçe Studio arayüzü ile 39 bağımsız proje altlığı.
- İsteğe bağlı yerel Excel dönüştürme, yedekleme ve geri yükleme.
- Ayrı çalışan dört hesaplama modüllü masaüstü önizlemesi.

## Kurgusal örnek projeyi çalıştırma

Python 3.12 önerilir. Depo kökünde:

```powershell
python -m pip install -r requirements-api.txt
python demo_workspace.py ../opencivil-demo.sqlite
$env:OPENCIVIL_DB = "../opencivil-demo.sqlite"
python api.py
```

Tarayıcıda http://127.0.0.1:8765/ adresini açın. Mukayeseli keşif ekranında iki senaryoyu karşılaştırın:

| Senaryo | Tutar (TRY) |
| --- | ---: |
| A — İlk keşif | 30.000,00 |
| B — Alternatif keşif | 34.200,00 |
| A−B | −4.200,00 |

Örnek rayiçler ve katsayılar tamamen kurgusaldır. Piyasa fiyatı veya KGM verisi değildir. Oluşturucu yalnızca depo dışındaki yeni bir dosyaya yazar; mevcut bir veritabanını değiştirmez.

Linux/macOS çalıştırma komutları ve testler için [İngilizce README](README.md) belgesini inceleyin.

## Güvenlik ve doğrulama

Studio yalnızca güvenilen yerel bilgisayarda çalıştırılmalıdır. Kullanıcı hesabı, şifreleme ve üretim düzeyinde yetkilendirme henüz yoktur. Şema v4 yükseltmesinden önce yedek alın. KGM dokümanlarını, gerçek şantiye bilgilerini, sözleşmeleri ve özel Excel dosyalarını GitHub'a yüklemeyin. Donatı kütle farkı doğrulanmış fire değildir; tüm mühendislik kuralları ayrıca kontrol edilmelidir.

GPL-3.0-only lisanslıdır ve garanti verilmez. [Yol haritası](ROADMAP.md) ve [gizlilik politikası](PRIVACY.md).
