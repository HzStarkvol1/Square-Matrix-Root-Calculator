"""Matris tersi (A⁻¹) hesaplama adımlarını okunaklı metne dönüştüren biçimlendirici.

Bu modül tamamen saf (UI'den bağımsız) fonksiyonlardan oluşur.
`InverseView` ("A^-1" sekmesi) yalnızca burada üretilen çok satırlı
metin bloklarını salt okunur olarak ekrana basar.
"""

from linear.domain.formatting import render_matrix
from linear.domain.inverse.models import (
    InverseMethod,
    InverseResult,
    InverseRowElimination,
    InverseRowOperation,
    InverseRowScale,
    InverseRowSwap,
)
from linear.domain.inverse.rule_gauss_jordan import multiply_matrices
from linear.domain.models import Matrix
from linear.domain.numbers import format_number


# =============================================================================
# 1. YARDIMCI MATRİS VE İŞLEM BİÇİMLENDİRİCİLERİ
# =============================================================================
def _brackets(row_index: int, row_count: int) -> tuple[str, str]:
    if row_count == 1:
        return ("[", "]")
    if row_index == 0:
        return ("⎡", "⎤")
    if row_index == row_count - 1:
        return ("⎣", "⎦")
    return ("⎢", "⎥")


def _indent_lines(text: str, prefix: str = "    ") -> str:
    return "\n".join(f"{prefix}{line}" if line else "" for line in text.splitlines())


def render_split_augmented_matrix(matrix: Matrix, split_col: int) -> str:
    """Genişletilmiş `[Sol | Sağ]` matrisini `split_col` ayraç çizgisiyle hizalı çizer.

    Özellikle `[A | In]` ve `[In | A⁻¹]` (n × 2n) gösterimleri için tasarlanmıştır.
    """
    row_count = len(matrix)
    if row_count == 0:
        return "[ ]"
    col_count = len(matrix[0])
    if not (1 <= split_col < col_count):
        raise ValueError(
            f"Geçersiz ayraç sütunu: {split_col} (toplam sütun: {col_count})."
        )

    str_rows = [[format_number(val) for val in row] for row in matrix]
    left_widths = [
        max(len(str_rows[r][c]) for r in range(row_count))
        for c in range(split_col)
    ]
    right_widths = [
        max(len(str_rows[r][c]) for r in range(row_count))
        for c in range(split_col, col_count)
    ]

    lines: list[str] = []
    for r, row in enumerate(str_rows):
        left_br, right_br = _brackets(r, row_count)
        left_part = "  ".join(
            row[c].rjust(left_widths[c]) for c in range(split_col)
        )
        right_part = "  ".join(
            row[split_col + idx].rjust(right_widths[idx])
            for idx in range(col_count - split_col)
        )
        lines.append(f"{left_br} {left_part}  │  {right_part} {right_br}")
    return "\n".join(lines)


def format_inverse_row_operation(op: InverseRowOperation) -> str:
    """Tek bir temel satır işlemini standart matematiksel gösterime çevirir."""
    if isinstance(op, InverseRowSwap):
        return f"R{op.first + 1} ↔ R{op.second + 1}"
    if isinstance(op, InverseRowScale):
        factor_text = format_number(op.factor)
        return f"R{op.row + 1} ← ({factor_text})·R{op.row + 1}"
    if isinstance(op, InverseRowElimination):
        if op.factor < 0:
            abs_text = format_number(-op.factor)
            return f"R{op.target + 1} ← R{op.target + 1} + ({abs_text})·R{op.source + 1}"
        factor_text = format_number(op.factor)
        return f"R{op.target + 1} ← R{op.target + 1} - ({factor_text})·R{op.source + 1}"
    raise TypeError(f"Bilinmeyen satır işlemi: {op!r}")


def _render_product_verification(matrix_a: Matrix, matrix_inv: Matrix) -> str:
    """`A · A⁻¹ = In` matris çarpımı doğrulamasını yan yana hizalı blok olarak çizer."""
    product = multiply_matrices(matrix_a, matrix_inv)
    a_lines = render_matrix(matrix_a).splitlines()
    inv_lines = render_matrix(matrix_inv).splitlines()
    prod_lines = render_matrix(product).splitlines()
    n = len(a_lines)
    mid = (n - 1) // 2

    lines: list[str] = []
    for i in range(n):
        dot = "·" if i == mid else " "
        eq = "=" if i == mid else " "
        lines.append(f"{a_lines[i]} {dot} {inv_lines[i]} {eq} {prod_lines[i]}")
    return "\n".join(lines)


# =============================================================================
# 2. "A^-1" SEKMESİ BÖLÜM BİÇİMLENDİRİCİLERİ
# =============================================================================
def format_inverse_overview(result: InverseResult) -> str:
    """1. Kart: Girilen A matrisini ve boyutuna göre seçilen ters alma kuralını üretir."""
    n = result.size
    lines: list[str] = [
        f"A ({n}×{n}) =",
        render_matrix(result.matrix),
        "",
        f"Uygulanan Yöntem : {result.method.value}",
    ]

    if result.method is InverseMethod.SCALAR_1X1:
        lines.append("Kural Özeti      : A = [a11] için a11 ≠ 0 ise A⁻¹ = [1 / a11] (girdinin çarpmaya göre tersi).")
    elif result.method is InverseMethod.THEOREM_2_14:
        lines.extend(
            [
                "Theorem 2.14     : A = [a  b ; c  d] matrisinin tersi ⇔ δ = ad - bc ≠ 0.",
                "Formül           : A⁻¹ = (1 / δ) · [ d  -b ; -c  a ]",
            ]
        )
    else:
        lines.extend(
            [
                "Inverse Method   : [ A | Iₙ ] genişletilmiş matrisi satır işlemleriyle RREF'e indirgenir.",
                f"  • Adım 1 : A ({n}×{n}) matrisinin sağına I{n} eklenerek [ A | I{n} ] ({n}×{2 * n}) kurulur.",
                f"  • Adım 2 : [ A | I{n} ] indirgenmiş satır basamak biçimine (RREF) dönüştürülür.",
                f"  • Adım 3 : Sol {n} sütun I{n} olmadıysa A tekildir (singular) — tersi yoktur.",
                f"  • Adım 4 : Sol {n} sütun I{n} olduysa sağ {n} sütun A⁻¹ ters matrisidir: [ A | I{n} ] → [ I{n} | A⁻¹ ].",
            ]
        )

    return "\n".join(lines)


def format_inverse_steps(result: InverseResult) -> str:
    """2. Kart: Seçilen kurala göre tüm hesaplama adımlarını ayrıntılı biçimde üretir."""
    # --- 1x1 ve 2x2 (Theorem 2.14) için adım blokları doğrudan yazdırılır ---
    if result.method is not InverseMethod.INVERSE_METHOD:
        lines: list[str] = []
        for idx, step in enumerate(result.steps):
            lines.append(step.title)
            lines.append(_indent_lines(step.detail, prefix="    "))
            if idx + 1 < len(result.steps):
                lines.append("")
        return "\n".join(lines)

    # --- 3x3 ve daha büyük matrisler için [A | In] → [In | A⁻¹] tam adım akışı ---
    n = result.size
    assert result.initial_augmented is not None
    assert result.rref_augmented is not None

    lines = [
        f"Adım 1 — Başlangıç Genişletilmiş Matrisi [ A | I{n} ]:",
        _indent_lines(render_split_augmented_matrix(result.initial_augmented, n)),
        "",
        "Adım 2 — Temel Satır İşlemleri ile İndirgenmiş Satır Basamak Biçimi (RREF):",
    ]

    if not result.row_steps:
        lines.append(
            f"    Matris zaten [ I{n} | I{n} ] indirgenmiş satır basamak biçimindedir; ek satır işlemi gerekmedi."
        )
        lines.append("")
    else:
        for row_step in result.row_steps:
            op_text = format_inverse_row_operation(row_step.operation)
            lines.append(f"    [{row_step.index}] ({row_step.phase})  {op_text}")
            lines.append(
                _indent_lines(
                    render_split_augmented_matrix(row_step.augmented_after, n),
                    prefix="        ",
                )
            )
            lines.append("")

    lines.append(f"Adım 3 — Elde Edilen RREF([ A | I{n} ]) Matrisi ve Sol Blok Kontrolü:")
    lines.append(
        _indent_lines(render_split_augmented_matrix(result.rref_augmented, n))
    )
    lines.append("")

    if result.is_invertible:
        lines.append(
            f"    ⇒ Sol {n} sütun I{n} birim matrisine dönüştü ([ A | I{n} ] → [ I{n} | A⁻¹])."
        )
        lines.append(
            f"    ⇒ Adım 4 gereği A tekil değildir (non-singular) ve sağ {n} sütun A⁻¹ ters matrisidir."
        )
    else:
        lines.append(
            f"    ⇒ Sol {n} sütun I{n} birim matrisine dönüşmedi (rank(A) = {result.rank} < {n})."
        )
        lines.append(
            "    ⇒ Adım 3 gereği A tekildir (singular); işlem durduruldu, A⁻¹ ters matrisi yoktur."
        )

    return "\n".join(lines)


def format_inverse_summary(result: InverseResult) -> str:
    """3. Kart: A⁻¹ ters matrisini (varsa) ve A·A⁻¹ = Iₙ doğrulamasını, yoksa tekillik mesajını üretir."""
    n = result.size

    if not result.is_invertible or result.inverse is None:
        reason_lines = [
            f"A ({n}×{n}) matrisinin tersi (A⁻¹) YOKTUR.",
            "",
            f"Kullanılan Yöntem : {result.method.value}",
        ]
        if result.method is InverseMethod.SCALAR_1X1:
            reason_lines.append("Neden             : a11 = 0 olduğundan 1 / a11 tanımsızdır (matris tekildir).")
        elif result.method is InverseMethod.THEOREM_2_14:
            reason_lines.append("Neden             : Theorem 2.14 gereği δ = det(A) = ad - bc = 0 olduğundan matris tekildir.")
        else:
            reason_lines.append(
                f"Neden             : [ A | I{n} ] matrisi RREF biçimine çevrildiğinde sol {n} sütun I{n} olmadı (rank(A) = {result.rank} < {n})."
            )
        return "\n".join(reason_lines)

    lines = [
        f"A⁻¹ ({n}×{n}) =",
        render_matrix(result.inverse),
        "",
        f"Doğrulama (A · A⁻¹ = I{n}):",
        _render_product_verification(result.matrix, result.inverse),
    ]
    return "\n".join(lines)
