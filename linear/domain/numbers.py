"""Sayı ayrıştırma ve biçimlendirme.

Tüm hesaplamalar `Fraction` ile kesin (yuvarlama hatasız) yapılır.
Kabul edilen girişler: `3`, `-2`, `2.5`, `2,5`, `1/3`, `-7/4`.
"""

from fractions import Fraction


def parse_number(text: str) -> Fraction:
    """Metni kesin bir rasyonel sayıya çevirir.

    Raises:
        ValueError: Metin boşsa veya geçerli bir sayı değilse.
    """
    cleaned = text.strip().replace(",", ".")
    if not cleaned:
        raise ValueError("boş hücre")
    try:
        return Fraction(cleaned)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"geçersiz sayı “{text.strip()}”") from exc


def is_valid_number_text(text: str) -> bool:
    """Metin boşsa (henüz girilmemiş) veya geçerli bir sayıysa `True`."""
    if not text.strip():
        return True
    try:
        parse_number(text)
    except ValueError:
        return False
    return True


def format_number(value: Fraction) -> str:
    """Tam sayıları `5`, diğerlerini `-7/3` biçiminde yazar."""
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def format_approx(value: Fraction, digits: int = 4) -> str:
    """Ondalık yaklaşık değeri sondaki sıfırlar atılmış olarak yazar."""
    text = f"{float(value):.{digits}f}".rstrip("0").rstrip(".")
    return "0" if text in {"-0", ""} else text
