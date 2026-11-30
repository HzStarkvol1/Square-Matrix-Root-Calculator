"""3x3 ve daha büyük kare matrisler için Ters Alma Yöntemi (Inverse Method).

Yöntem — Method for Finding the Inverse of a Matrix (if it exists):
    Step 1: A (n × n) matrisinin sağına Iₙ birim matrisi eklenerek n × 2n
            boyutunda genişletilmiş [A | Iₙ] matrisi oluşturulur.
    Step 2: Temel satır işlemleri (satır değişimi, satır ölçekleme, satır yok etme)
            kullanılarak [A | Iₙ] matrisi indirgenmiş satır basamak biçimine
            (Reduced Row Echelon Form — RREF) dönüştürülür.
    Step 3: İlk n sütun Iₙ birim matrisine dönüşmediyse A tekildir (singular);
            işlem sonlandırılır ve tersi yoktur.
    Step 4: İlk n sütun Iₙ birim matrisine dönüştüyse A tekil değildir (non-singular)
            ve son n sütun A⁻¹ ters matrisini verir: [A | Iₙ] → [Iₙ | A⁻¹].
"""

from fractions import Fraction

from linear.domain.inverse.models import (
    InverseMethod,
    InverseResult,
    InverseRowElimination,
    InverseRowScale,
    InverseRowStep,
    InverseRowSwap,
    InverseStatus,
    InverseStep,
)
from linear.domain.models import Matrix

type _MutableRows = list[list[Fraction]]


# =============================================================================
# 1. SAF MATRİS YARDIMCILARI (BİRİM MATRİS & MATRİS ÇARPIMI)
# =============================================================================
def identity_matrix(size: int) -> Matrix:
    """`size × size` boyutunda Iₙ birim matrisini üretir."""
    if size < 1:
        raise ValueError(f"Birim matris boyutu en az 1 olmalıdır (verilen: {size}).")
    return tuple(
        tuple(Fraction(1) if row == col else Fraction(0) for col in range(size))
        for row in range(size)
    )


def multiply_matrices(left: Matrix, right: Matrix) -> Matrix:
    """İki kesin (Fraction) matrisin çarpımını (`left · right`) hesaplar."""
    if not left or not right or len(left[0]) != len(right):
        raise ValueError("Matris çarpımı için boyutlar uyumsuz.")
    row_count = len(left)
    inner = len(right)
    col_count = len(right[0])
    return tuple(
        tuple(
            sum(
                (left[i][k] * right[k][j] for k in range(inner)),
                start=Fraction(0),
            )
            for j in range(col_count)
        )
        for i in range(row_count)
    )


def _snapshot(rows: _MutableRows) -> Matrix:
    return tuple(tuple(row) for row in rows)


def _augment_with_identity(matrix: Matrix) -> _MutableRows:
    """n × n matrisi sağından Iₙ birim matrisi ile genişleterek n × 2n kopya üretir."""
    n = len(matrix)
    ident = identity_matrix(n)
    return [[*matrix[r], *ident[r]] for r in range(n)]


# =============================================================================
# 2. [A | In] → RREF SATIR İNDİRGEME MOTORU (INVERSE METHOD)
# =============================================================================
def inverse_gauss_jordan(matrix: Matrix) -> InverseResult:
    """[A | Iₙ] → [Iₙ | A⁻¹] yöntemiyle (Inverse Method) matris tersini hesaplar.

    Args:
        matrix: n × n (n >= 1) kare matris (uygulamada n >= 3 için seçilir).

    Raises:
        ValueError: Matris boşsa veya kare değilse.
    """
    n = len(matrix)
    if n == 0 or any(len(row) != n for row in matrix):
        raise ValueError("Ters matris hesabı için boş olmayan kare (n × n) matris gereklidir.")

    # --- Step 1: [A | Iₙ] genişletilmiş matrisini oluştur ---
    rows = _augment_with_identity(matrix)
    initial_augmented = _snapshot(rows)

    row_steps: list[InverseRowStep] = []
    pivots: list[tuple[int, int]] = []
    step_counter = 0

    def record_step(
        phase: str,
        operation: InverseRowSwap | InverseRowScale | InverseRowElimination,
    ) -> None:
        nonlocal step_counter
        step_counter += 1
        row_steps.append(
            InverseRowStep(
                index=step_counter,
                phase=phase,
                operation=operation,
                augmented_after=_snapshot(rows),
            )
        )

    # --- Step 2A: İleri Yok Etme (Satır Basamak Biçimi, pivotlar = 1) ---
    forward_phase = "İleri Yok Etme"
    pivot_row = 0
    for col in range(n):
        found_row = next((r for r in range(pivot_row, n) if rows[r][col] != 0), None)
        if found_row is None:
            continue

        # Pivot satırını aktif konuma taşı (gerekliyse Rᵢ ↔ Rⱼ)
        if found_row != pivot_row:
            rows[pivot_row], rows[found_row] = rows[found_row], rows[pivot_row]
            record_step(forward_phase, InverseRowSwap(pivot_row, found_row))

        # Pivot değerini 1'e normalize et (gerekliyse Rᵢ ← (1/pivot)·Rᵢ)
        pivot_val = rows[pivot_row][col]
        if pivot_val != 1:
            scale = Fraction(1, 1) / pivot_val
            rows[pivot_row] = [val * scale for val in rows[pivot_row]]
            record_step(forward_phase, InverseRowScale(pivot_row, scale))

        # Pivotun altındaki tüm satırlarda bu sütunu sıfırla
        for target_row in range(pivot_row + 1, n):
            factor = rows[target_row][col]
            if factor != 0:
                rows[target_row] = [
                    t_val - factor * s_val
                    for t_val, s_val in zip(rows[target_row], rows[pivot_row], strict=True)
                ]
                record_step(
                    forward_phase,
                    InverseRowElimination(target_row, pivot_row, factor),
                )

        pivots.append((pivot_row, col))
        pivot_row += 1

    # --- Step 2B: Geri Yok Etme (İndirgenmiş Satır Basamak Biçimi — RREF) ---
    backward_phase = "Geri Yok Etme"
    for p_row, p_col in reversed(pivots):
        for target_row in range(p_row):
            factor = rows[target_row][p_col]
            if factor != 0:
                rows[target_row] = [
                    t_val - factor * s_val
                    for t_val, s_val in zip(rows[target_row], rows[p_row], strict=True)
                ]
                record_step(
                    backward_phase,
                    InverseRowElimination(target_row, p_row, factor),
                )

    rref_augmented = _snapshot(rows)
    left_block: Matrix = tuple(row[:n] for row in rref_augmented)
    right_block: Matrix = tuple(row[n:] for row in rref_augmented)
    ident = identity_matrix(n)
    rank = len(pivots)

    # --- Step 3 & Step 4: Sol n sütunun Iₙ kontrolü ---
    if left_block != ident:
        steps = (
            InverseStep(
                title=f"Adım 1: [A | I{n}] Genişletilmiş Matrisinin Oluşturulması",
                detail=f"{n}×{n} boyutundaki A matrisi, sağına I{n} birim matrisi eklenerek {n}×{2 * n} genişletilmiş matrisine dönüştürüldü.",
            ),
            InverseStep(
                title="Adım 2: İndirgenmiş Satır Basamak Biçimine (RREF) Dönüştürme",
                detail=f"Toplam {len(row_steps)} temel satır işlemi uygulandı.",
            ),
            InverseStep(
                title=f"Adım 3: Sol {n} Sütunun I{n} Kontrolü (Tekil Matris)",
                detail=(
                    f"İndirgenmiş satır basamak biçimindeki ilk {n} sütun I{n} birim matrisine dönüşmedi "
                    f"(rank(A) = {rank} < {n}).\n"
                    "Inverse Method Adım 3 gereği A tekildir (singular); işlem durduruldu ve A⁻¹ yoktur."
                ),
            ),
        )
        return InverseResult(
            matrix=matrix,
            size=n,
            method=InverseMethod.INVERSE_METHOD,
            status=InverseStatus.SINGULAR,
            inverse=None,
            steps=steps,
            initial_augmented=initial_augmented,
            rref_augmented=rref_augmented,
            row_steps=tuple(row_steps),
            rank=rank,
        )

    steps = (
        InverseStep(
            title=f"Adım 1: [A | I{n}] Genişletilmiş Matrisinin Oluşturulması",
            detail=f"{n}×{n} boyutundaki A matrisi, sağına I{n} birim matrisi eklenerek {n}×{2 * n} genişletilmiş matrisine dönüştürüldü.",
        ),
        InverseStep(
            title="Adım 2: İndirgenmiş Satır Basamak Biçimine (RREF) Dönüştürme",
            detail=(
                f"Toplam {len(row_steps)} temel satır işlemi uygulandı."
                if row_steps
                else f"Matris zaten [I{n} | I{n}] indirgenmiş satır basamak biçiminde olduğundan ek işlem gerekmedi."
            ),
        ),
        InverseStep(
            title=f"Adım 3–4: [I{n} | A⁻¹] Doğrulaması ve Ters Matrisin Okunması",
            detail=(
                f"İlk {n} sütun I{n} birim matrisine dönüştü (rank(A) = {n}).\n"
                f"A tekil değildir (non-singular) ve son {n} sütun A⁻¹ ters matrisini verir."
            ),
        ),
    )

    return InverseResult(
        matrix=matrix,
        size=n,
        method=InverseMethod.INVERSE_METHOD,
        status=InverseStatus.INVERTIBLE,
        inverse=right_block,
        steps=steps,
        initial_augmented=initial_augmented,
        rref_augmented=rref_augmented,
        row_steps=tuple(row_steps),
        rank=rank,
    )
