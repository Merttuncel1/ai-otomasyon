# SmartSort 🗂️

[English](README.md) | **Türkçe**

Dağınık klasörleri (mesela İndirilenler) düzenleyen küçük bir komut satırı aracı. Dosyaları basit kurallarla kategori klasörlerine ayırır, kuralların yerleştiremediği dosyalar için istersen bir yapay zeka modeline (Claude) sorabilir. Varsayılan olarak güvenlidir: önce bir plan gösterir, hiçbir dosyanın üzerine yazmaz ve son çalıştırmayı geri alabilir. Araç İngilizce ve Türkçe konuşur.

## Neden yaptım

Yapay Zeka Mühendisliği öğrencisiyim ve kendi İndirilenler klasörüm çok dağınık. Düz Python otomasyonunu bir yapay zeka modeliyle, hem işe yarar hem de güvenilir olacak şekilde birleştirebileceğim pratik bir ilk proje istedim. Yapay zeka sadece belirsiz dosyalar için yedek bir yardımcı, araç onsuz da tamamen çevrimdışı çalışır.

## Özellikler

- **Varsayılan olarak deneme modu**: neyin taşınacağını gösterir, `--apply` vermeden hiçbir şey değişmez
- **Kural tabanlı sıralama**, dosya uzantısına göre (Images, Documents, Spreadsheets, Code, Archives, Audio, Video, Installers)
- **İsteğe bağlı yapay zeka desteği** (`--ai`): uzantısı bilinmeyen dosyalar için Claude, dosya adına ve kısa bir metin önizlemesine bakarak mevcut kategorilerden birini seçer
- **Geri alma**: her çalıştırma bir kayıt tutar, `smartsort undo` dosyaları yerine koyar
- **Üzerine yazma yok**: aynı isimli dosyalar `report_1.pdf`, `report_2.pdf` gibi adlandırılır
- **İki dilli**: İngilizce ve Türkçe mesajlar (`--lang en` / `--lang tr`)
- **Testli**: 12 pytest testi, GitHub Actions ile otomatik çalışır

## Kurulum

Python 3.10 veya üzeri gerekir.

```bash
git clone https://github.com/Merttuncel1/ai-otomasyon.git
cd ai-otomasyon
pip install -e .            # sadece kurallar, çevrimdışı çalışır
pip install -e ".[ai]"      # isteğe bağlı yapay zeka desteğini de kurar
```

## Kullanım

```bash
# 1. Önizleme (hiçbir şey taşınmaz)
smartsort --lang tr organize ~/Downloads

# 2. Dosyaları gerçekten taşı
smartsort --lang tr organize ~/Downloads --apply

# 3. Vazgeçtin mi? Son çalıştırmayı geri al
smartsort --lang tr undo ~/Downloads
```

Örnek çıktı:

```text
Downloads için plan (6 dosya):
  budget.xlsx  ->  Spreadsheets/
  cv.pdf  ->  Documents/
  holiday.jpg  ->  Images/
  notes.xyz  ->  Other/
  script.py  ->  Code/
  setup.exe  ->  Installers/
Sadece deneme çalıştırması. Hiçbir şey taşınmadı. Dosyaları taşımak için --apply ile tekrar çalıştır.
```

Dili bir kere ayarlamak için `SMARTSORT_LANG=tr` ortam değişkenini de kullanabilirsin.

### İsteğe bağlı: Yapay zeka modu

```bash
export ANTHROPIC_API_KEY="anahtarin"     # Windows PowerShell: $env:ANTHROPIC_API_KEY="anahtarin"
smartsort organize ~/Downloads --ai
```

Gizlilik notu: `--ai` ile modele sadece dosya adı ve düz metin dosyalarının ilk 500 karakteri gönderilir, o da sadece kuralların sınıflandıramadığı dosyalar için. Anahtar yoksa, internet yoksa ya da model geçersiz bir cevap verirse SmartSort sessizce `Other` klasörüne döner.

## Proje yapısı

```text
src/smartsort/
  rules.py       uzantı -> kategori kuralları
  organizer.py   taşımaları planla, uygula ve geri al
  ai.py          isteğe bağlı Claude tabanlı sınıflandırıcı
  i18n.py        İngilizce / Türkçe mesajlar
  cli.py         komut satırı arayüzü
tests/           pytest test paketi
.github/workflows/ci.yml   her push'ta testleri çalıştırır
```

## Testleri çalıştırma

```bash
pip install -e ".[dev]"
pytest
```

## Sonraki adım fikirleri

- Tarihe göre sıralama (örn. `2026/10`) modu
- Ayar dosyasından özel kurallar
- Daha fazla dil

## Hakkımda

Ben **Mert Tuncel**, Üsküp'te (Kuzey Makedonya) Uluslararası Balkan Üniversitesi'nde Yapay Zeka Mühendisliği okuyorum. Python öğreniyorum ve küçük yapay zeka ve otomasyon projeleri geliştiriyorum.

GitHub: [@Merttuncel1](https://github.com/Merttuncel1)

## Lisans

MIT, bkz. [LICENSE](LICENSE).
