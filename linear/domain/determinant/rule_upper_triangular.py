"""4x4 ve daha büyük kare matrisler için Üst Üçgen Matrisi determinant kuralı.

Yöntem:
    1. Matris, temel satır işlemleri (satır değiştirme ve satır yok etme)
       kullanılarak üst üçgen matris (U) biçimine indirgenir:
       - Satır yok etme (Rᵢ ← Rᵢ - k·Rⱼ) determinantı değiştirmez.
       - Her satır değişimi (Rᵢ ↔ Rⱼ) determinantın işaretini ters çevirir (× -1).
    2. Üst üçgen matrisin ana köşegen elemanları çarpılır:
       det = (-1)^(satır_değişimi_sayısı) · u11 · u22 · ... · unn
"""

from fractions import Fraction

from linear.domain.determinant.models import (
    DeterminantMethod,
    DeterminantResult,
    DeterminantStep,
)
from linear.domain.formatting import format_row_operation, render_matrix
from linear.domain.gauss_jordan import RowElimination, RowOperation, RowSwap
from linear.domain.models import Matrix
from linear.domain.numbers import format_number

type _MutableRows = list[list[Fraction]]


# =============================================================================
# YARDIMCI FONKSİYONLAR
# =============================================================================
def _paren(value: Fraction) -> str:
    """Negatif veya kesirli sayıları çarpım zincirinde parantez içinde gösterir."""
    text = format_number(value)
    if value < 0 or value.denominator != 1:
        return f"({text})"
    return text


def _reduce_to_upper_triangular(
    matrix: Matrix,
) -> tuple[Matrix, tuple[RowOperation, ...], int]:
    """Kare matrisi satır işlemleriyle üst üçgen (U) biçimine dönüştürür.

    Returns:
        (upper_matrix, operations, swap_count) üçlüsü:
          - upper_matrix: Köşegenin altındaki tüm elemanları 0 olan U matrisi.
          - operations: Uygulanan tüm satır işlemlerinin sıralı kaydı.
          - swap_count: Yapılan satır değişimi (Rᵢ ↔ Rⱼ) sayısı.
    """
    n = len(matrix)
    # Orijinal değişmez matrisi bozmamak için çalışma kopyası oluşturulur.
    rows: _MutableRows = [list(row) for row in matrix]
    operations: list[RowOperation] = []
    swap_count = 0

    for col in range(n):
        # Mevcut sütunda köşegen ve altındaki ilk sıfır olmayan pivot aranır.
        pivot_row = next((r for r in range(col, n) if rows[r][col] != 0), None)
        if pivot_row is None:
            # Bu sütunda köşegen ve altı zaten tamamen 0; sonraki sütuna geçilir.
            continue

        # Pivot köşegende değilse satır değişimi yapılır (determinant işareti döner).
        if pivot_row != col:
            rows[col], rows[pivot_row] = rows[pivot_row], rows[col]
            operations.append(RowSwap(col, pivot_row))
            swap_count += 1

        pivot_val = rows[col][col]

        # Pivot satırının altındaki tüm satırlarda bu sütun sıfırlanır.
        for target_row in range(col + 1, n):
            if rows[target_row][col] == 0:
                continue
            factor = rows[target_row][col] / pivot_val
            rows[target_row] = [
                target_val - factor * source_val
                for target_val, source_val in zip(
                    rows[target_row], rows[col], strict=True
                )
            ]
            operations.append(RowElimination(target_row, col, factor))

    upper_matrix = tuple(tuple(row) for row in rows)
    return upper_matrix, tuple(operations), swap_count


# =============================================================================
# 4x4 VE DAHA BÜYÜK MATRİSLER İÇİN ÜST ÜÇGEN DETERMINANT HESAPLAYICI
# =============================================================================
def determinant_upper_triangular(matrix: Matrix) -> DeterminantResult:
    """Kare matrisi üst üçgen matrise çevirip köşegen çarpımıyla determinantı hesaplar.

    Args:
        matrix: n × n (n >= 1) kare matris (uygulamada n >= 4 için seçilir).

    Raises:
        ValueError: Matris boşsa veya kare değilse.
    """
    # --- Girdi boyutu doğrulaması ---
    n = len(matrix)
    if n == 0 or any(len(row) != n for row in matrix):
        raise ValueError("Determinant hesabı için boş olmayan kare matris gereklidir.")

    # --- 1. Üst üçgen matrise indirgeme ---
    upper_matrix, operations, swap_count = _reduce_to_upper_triangular(matrix)

    # --- 2. Ana köşegen elemanlarının toplanması ve çarpılması ---
    diagonal = tuple(upper_matrix[i][i] for i in range(n))
    diagonal_product = Fraction(1)
    for item in diagonal:
        diagonal_product *= item

    # --- 3. Satır değişiminden kaynaklanan işaret katsayısının uygulanması ---
    sign = Fraction(-1 if swap_count % 2 == 1 else 1)
    det_value = sign * diagonal_product

    # --- 4. İşlem adımlarının junior dostu ve adım adım metinleştirilmesi ---
    if operations:
        ops_lines = [
            f"  {idx}. {format_row_operation(op)}"
            for idx, op in enumerate(operations, start=1)
        ]
        ops_detail = "\n".join(ops_lines)
    else:
        ops_detail = "  Matris zaten üst üçgen biçiminde; ek satır işlemi gerekmedi."

    diag_names = ", ".join(f"u{i + 1}{i + 1}={format_number(val)}" for i, val in enumerate(diagonal))
    diag_expr = " · ".join(_paren(val) for val in diagonal)
    sign_label = "+1" if sign > 0 else "-1"

    steps = (
        DeterminantStep(
            title="1) Üst Üçgen Matrise İndirgeme (Satır İşlemleri)",
            detail=ops_detail,
        ),
        DeterminantStep(
            title="2) Elde Edilen Üst Üçgen Matris (U)",
            detail=render_matrix(upper_matrix),
        ),
        DeterminantStep(
            title="3) Ana Köşegen Elemanlarının Çarpımı",
            detail=(
                f"Köşegen elemanları : {diag_names}\n"
                f"Köşegen çarpımı    : {diag_expr} = {format_number(diagonal_product)}"
            ),
        ),
        DeterminantStep(
            title="4) Satır Değişimi İşareti ve Sonuç",
            detail=(
                f"Satır değişimi sayısı (s) = {swap_count}  →  (-1)^{swap_count} = {sign_label}\n"
                f"det = ({sign_label}) · {_paren(diagonal_product)} = {format_number(det_value)}"
            ),
        ),
    )

    return DeterminantResult(
        matrix=matrix,
        size=n,
        method=DeterminantMethod.UPPER_TRIANGULAR,
        value=det_value,
        steps=steps,
        upper_matrix=upper_matrix,
        swap_count=swap_count,
        diagonal_values=diagonal,
    )
