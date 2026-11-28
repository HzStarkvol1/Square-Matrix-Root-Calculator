# Linear — Gauss-Jordan Doğrusal Denklem Çözücü (Python Textual)

[Textual](https://textual.textualize.io/) ile geliştirilmiş, **klavye odaklı**, **duyarlı (responsive)** ve
yumuşak temalı bir doğrusal denklem sistemi (`AX = C`) çözücü terminal uygulaması.

## Özellikler

- **Katsayılar Matrisi (A):** `1x1`, `2x2`, `3x3` ve `4x4` kare matris türleri için ok tuşları ve `Enter` ile kontrol edilen girdi alanı ve canlı matris önizlemesi.
- **Sonuç Matrisi (C):** Seçili matris boyutuyla (`1x1`..`4x4`) senkronize sonuç matrisi girdi alanı ve denklem satırı eşleşmesi.
- **Kökler (Salt Okunur):** **Gauss-Jordan** yöntemiyle adım adım:
  1. Başlangıç genişletilmiş matris `[A | C]`
  2. İleri yok etme ile **Üst Üçgen Matris** ve uygulanan satır işlemleri
  3. Geri yok etme ile **Köşegen Matris** ve uygulanan satır işlemleri
  4. **Kökler Matrisi (`X`)** ve `x1, x2, x3, x4` değişken değerleri
- **Temsili Denklem Sistemi (Salt Okunur):** `AX = C` genel matris denklemi, seçilen boyuta göre (`1x1` → 1 bilinmeyenli 1 denklem, `2x2` → 2 bilinmeyenli 2 denklem, `3x3` → 3 bilinmeyenli 3 denklem, `4x4` → 4 bilinmeyenli 4 denklem) sembolik ve cebirsel denklem sistemi.

## Kurulum ve Çalıştırma

```powershell
.\.venv\Scripts\Activate.ps1
pip install -e .
python -m linear
```

## Klavye Kullanımı

| Tuş            | İşlev                                                        |
| -------------- | ------------------------------------------------------------ |
| `↑` / `↓`      | Menüde veya matris satırları arasında yukarı / aşağı gezin   |
| `←` / `→`      | Boyut seçicide (`1x1`..`4x4`) veya matris sütunlarında gezin |
| `enter`        | Seçili boyutu uygula veya sonraki matris hücresine ilerle    |
| `esc`          | İçerik alanından sol menüye geri dön                         |
| `tab`          | Sonraki odak alanı                                           |
| `q` / `ctrl+q` | Çıkış (onay diyaloğu)                                        |
