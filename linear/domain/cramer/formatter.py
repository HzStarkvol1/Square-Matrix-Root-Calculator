"""Cramer Metodu ve determinant adımlarını okunaklı metne dönüştüren biçimlendirici.

Bu modül tamamen saf (UI'den bağımsız) fonksiyonlar içerir.
`CramerView` ekranı yalnızca bu fonksiyonların ürettiği çok satırlı
metin bloklarını salt okunur olarak ekranda gösterir.
"""

from fractions import Fraction

from linear.domain.cramer.models import (
    CramerColumnEntry,
    CramerResult,
    CramerStatus,
)
from linear.domain.determinant.models import DeterminantResult
from linear.domain.formatting import (
    format_root_line,
    render_matrix,
    render_text_matrix,
    variable_names,
)
from linear.domain.numbers import format_approx, format_number


# =============================================================================
# YARDIMCI BİÇİMLENDİRME FONKSİYONLARI
# =============================================================================
def _format_value_with_approx(value: Fraction) -> str:
    """Tam sayıyı yalın, kesirli sayıyı ise ondalık yaklaşığıyla birlikte yazar."""
    exact = format_number(value)
    if value.denominator == 1:
        return exact
    return f"{exact}  (≈ {format_approx(value)})"


def _paren(value: Fraction) -> str:
    """Bölme formülünde negatif veya kesirli değerleri parantez içinde gösterir."""
    text = format_number(value)
    if value < 0 or value.denominator != 1:
        return f"({text})"
    return text


def _indent_lines(text: str, prefix: str = "    ") -> str:
    """Çok satırlı bir metnin tüm satırlarını belirtilen girinti ile hizalar."""
    return "\n".join(f"{prefix}{line}" for line in text.splitlines())


# =============================================================================
# 1. DETERMINANT ADIM BLOĞU BİÇİMLENDİRİCİ
#    Bir matrisin (A veya Aᵢ) tüm determinant hesaplama adımlarını metne döker.
# =============================================================================
def format_determinant_block(matrix_label: str, result: DeterminantResult) -> str:
    """Matrisin kendisini, seçilen kuralı ve işlem işlem determinant adımlarını üretir.

    Args:
        matrix_label: Gösterilecek matris etiketi (ör. `"A"` veya `"A1"`).
        result: Hesaplanmış `DeterminantResult` nesnesi.
    """
    lines: list[str] = [
        f"{matrix_label} ({result.size}×{result.size}) =",
        render_matrix(result.matrix),
        "",
        f"Uygulanan Kural : {result.method.value}",
    ]

    for step in result.steps:
        lines.append(f"• {step.title}:")
        lines.append(_indent_lines(step.detail, prefix="    "))

    lines.append("")
    lines.append(f"⇒ det({matrix_label}) = {_format_value_with_approx(result.value)}")
    return "\n".join(lines)


# =============================================================================
# 2. TEK BİR Aᵢ MATRİSİ VE KÖK FORMÜLÜ BLOĞU
#    Sütun değişimi açıklamasını, det(Aᵢ) adımlarını ve xᵢ = det(Aᵢ)/det(A) hesabını üretir.
# =============================================================================
def format_column_entry_block(entry: CramerColumnEntry, det_a: Fraction) -> str:
    """Tek bir bilinmeyen (xᵢ) için Aᵢ oluşturma, det(Aᵢ) adımları ve xᵢ oranını biçimlendirir."""
    col_no = entry.index + 1
    label = f"A{col_no}"

    lines: list[str] = [
        f"Adım: A matrisinin {col_no}. sütunu yerine C sonuç vektörü konularak {label} oluşturulur.",
        "",
        format_determinant_block(label, entry.determinant),
        "",
    ]

    det_ai_val = entry.determinant.value
    if det_a != 0 and entry.root is not None:
        lines.append(
            f"Kök Hesabı: {entry.variable_name} = det({label}) / det(A) = "
            f"{_paren(det_ai_val)} / {_paren(det_a)} = {_format_value_with_approx(entry.root)}"
        )
    else:
        lines.append(
            f"Kök Hesabı: {entry.variable_name} = det({label}) / det(A) = "
            f"{_paren(det_ai_val)} / 0  →  Bölüm tanımsız (det(A) = 0)"
        )

    return "\n".join(lines)


# =============================================================================
# 3. CRAMER KÖKLER VE SONUÇ ÖZETİ BLOĞU
#    Tüm xᵢ = det(Aᵢ) / det(A) oranlarını ve X sütun matrisini bir arada gösterir.
# =============================================================================
def format_cramer_roots_summary(result: CramerResult) -> str:
    """Cramer Metodu'nun son aşamasını (kök formülleri + X matrisi veya tekillik uyarısı) üretir."""
    det_a_val = result.det_a.value

    # --- Durum A: det(A) == 0 (Cramer ile tekil kök bulunamaz) ---
    if result.status is not CramerStatus.UNIQUE or result.roots is None:
        det_summary = ",  ".join(
            f"det(A{e.index + 1}) = {format_number(e.determinant.value)}"
            for e in result.entries
        )
        if result.status is CramerStatus.SINGULAR_INCONSISTENT:
            explanation = (
                "det(A) = 0 ve en az bir det(Aᵢ) ≠ 0 olduğu için sistem tutarsızdır.\n"
                "Bu denklem sisteminin çözümü yoktur (Cramer formülünde payda 0'dır)."
            )
        else:
            explanation = (
                "det(A) = 0 ve tüm det(Aᵢ) = 0 olduğu için sistem tekil (bağımlı/belirsiz) yapıdadır.\n"
                "Cramer Metodu yalnızca det(A) ≠ 0 olan tek çözümlü sistemlere uygulanabilir.\n"
                "Sistemin sonsuz çözümlü mü yoksa tutarsız mı olduğunu 'Kökler' sekmesinden inceleyebilirsiniz."
            )
        return (
            f"det(A) = 0  |  {det_summary}\n\n"
            f"Tekil çözüm hesaplanamadı:\n{explanation}"
        )

    # --- Durum B: det(A) != 0 (Tüm kökler tek ve kesin olarak bulundu) ---
    formula_lines: list[str] = [
        f"det(A) = {_format_value_with_approx(det_a_val)} ≠ 0 olduğundan Cramer Metodu uygulanabilir:",
        "",
    ]
    for entry in result.entries:
        assert entry.root is not None
        col_no = entry.index + 1
        formula_lines.append(
            f"  {entry.variable_name} = det(A{col_no}) / det(A) = "
            f"{_paren(entry.determinant.value)} / {_paren(det_a_val)} = "
            f"{_format_value_with_approx(entry.root)}"
        )

    # X = [x1 .. xn]^T = [v1 .. vn]^T matris görünümü
    n = result.size
    vars_ = variable_names(n)
    var_matrix = render_text_matrix([[v] for v in vars_])
    val_matrix = render_text_matrix([[format_number(val)] for val in result.roots])
    mid = (n - 1) // 2

    x_lines: list[str] = []
    for i in range(n):
        prefix = "X = " if i == mid else "    "
        eq = " = " if i == mid else "   "
        x_lines.append(f"{prefix}{var_matrix[i]}{eq}{val_matrix[i]}")

    root_lines = [format_root_line(i, val) for i, val in enumerate(result.roots)]

    return (
        "\n".join(formula_lines)
        + "\n\n"
        + "\n".join(x_lines)
        + "\n\nKökler:  "
        + "   |   ".join(root_lines)
    )
