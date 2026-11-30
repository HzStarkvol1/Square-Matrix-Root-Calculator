"""Cramer Metodu doğrusal denklem sistemi çözücüsü.

Yöntem adımları (AX = C):
    1. Katsayılar matrisi A'nın determinantı `det(A)` hesaplanır.
    2. Her i = 1..n için, A matrisinin i-inci sütunu yerine C sonuç vektörü
       konularak `Aᵢ` matrisi oluşturulur ve `det(Aᵢ)` hesaplanır.
    3. Eğer `det(A) ≠ 0` ise her kök şu formülle bulunur:
           xᵢ = det(Aᵢ) / det(A)
    4. Eğer `det(A) == 0` ise Cramer Metodu tekil çözüm üretemez; `det(Aᵢ)`
       değerlerine bakılarak sistemin tutarsız ya da belirsiz (tekil) olduğu raporlanır.
"""

from linear.domain.cramer.models import (
    CramerColumnEntry,
    CramerResult,
    CramerStatus,
)
from linear.domain.determinant.calculator import calculate_determinant
from linear.domain.formatting import variable_names
from linear.domain.models import Matrix, Vector
from linear.domain.parsing import LinearSystem


# =============================================================================
# 1. SÜTUN DEĞİŞTİRME YARDIMCISI (A → Aᵢ)
#    A matrisinin belirtilen sütununu C sonuç vektörü ile değiştirir.
# =============================================================================
def replace_column(matrix_a: Matrix, vector_c: Vector, col_index: int) -> Matrix:
    """A matrisinin `col_index` sütununa C vektörünü yerleştirerek Aᵢ matrisini üretir.

    Args:
        matrix_a: n × n katsayılar matrisi (A).
        vector_c: n × 1 sonuç vektörü (C).
        col_index: Değiştirilecek 0-tabanlı sütun indeksi (0 <= col_index < n).

    Returns:
        Yeni oluşturulan değişmez (immutable) Aᵢ matrisi.

    Raises:
        ValueError: Boyutlar uyumsuzsa veya sütun indeksi geçersizse.
    """
    n = len(matrix_a)
    if n == 0 or len(vector_c) != n or any(len(row) != n for row in matrix_a):
        raise ValueError("A matrisi n × n ve C vektörü n elemanlı olmalıdır.")
    if not (0 <= col_index < n):
        raise ValueError(f"Geçersiz sütun indeksi: {col_index} (0..{n - 1} olmalı).")

    replaced_rows = []
    for row_idx in range(n):
        new_row = list(matrix_a[row_idx])
        new_row[col_index] = vector_c[row_idx]
        replaced_rows.append(tuple(new_row))
    return tuple(replaced_rows)


# =============================================================================
# 2. ANA CRAMER ÇÖZÜCÜSÜ
#    det(A), tüm det(Aᵢ) ve kökleri kesin (Fraction) aritmetikle hesaplar.
# =============================================================================
def solve_cramer(system: LinearSystem) -> CramerResult:
    """Doğrulanmış `LinearSystem` (AX = C) girdisini Cramer Metodu ile çözer."""
    n = system.size
    vars_ = variable_names(n)

    # --- Aşama 1: Katsayılar matrisi A'nın determinantını hesapla ---
    det_a_result = calculate_determinant(system.a)
    det_a_value = det_a_result.value

    # --- Aşama 2: Her değişken için Aᵢ matrisini kur ve det(Aᵢ)'yi hesapla ---
    entries: list[CramerColumnEntry] = []
    for col_index in range(n):
        matrix_ai = replace_column(system.a, system.c, col_index)
        det_ai_result = calculate_determinant(matrix_ai)

        # det(A) != 0 ise kök kesin kesir bölmesi ile hesaplanır; değilse None bırakılır.
        root_value = (
            det_ai_result.value / det_a_value if det_a_value != 0 else None
        )

        entries.append(
            CramerColumnEntry(
                index=col_index,
                variable_name=vars_[col_index],
                matrix=matrix_ai,
                determinant=det_ai_result,
                root=root_value,
            )
        )

    # --- Aşama 3: Sistemin çözüm durumunu ve X kök vektörünü belirle ---
    if det_a_value != 0:
        roots = tuple(
            entry.root for entry in entries if entry.root is not None
        )
        return CramerResult(
            size=n,
            status=CramerStatus.UNIQUE,
            matrix_a=system.a,
            vector_c=system.c,
            det_a=det_a_result,
            entries=tuple(entries),
            roots=roots,
        )

    # det(A) == 0 durumu: herhangi bir det(Aᵢ) != 0 ise sistem kesinlikle tutarsızdır.
    has_nonzero_numerator = any(entry.determinant.value != 0 for entry in entries)
    status = (
        CramerStatus.SINGULAR_INCONSISTENT
        if has_nonzero_numerator
        else CramerStatus.SINGULAR_INDETERMINATE
    )

    return CramerResult(
        size=n,
        status=status,
        matrix_a=system.a,
        vector_c=system.c,
        det_a=det_a_result,
        entries=tuple(entries),
        roots=None,
    )
