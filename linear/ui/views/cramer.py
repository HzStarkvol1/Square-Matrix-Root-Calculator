"""Cramer Metodu ile adım adım determinant ve kök hesaplama (Salt Okunur) görünümü.

Bu görünüm, kullanıcının 'Katsayılar Matrisi(A)' ve 'Sonuç Matrisi(C)'
sekmelerinde girdiği aktif matrisleri okur; tüm determinantları boyutuna
uygun kuralla hesaplar ve Cramer Metodu'nun her aşamasını salt okunur
kartlar halinde ekrana yazdırır.
"""

from typing import override

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Label, Static

from linear.core.base_view import BaseView
from linear.core.descriptors import ViewMeta
from linear.domain import (
    MAX_SIZE,
    SystemInput,
    SystemInputError,
    parse_system,
    render_augmented_matrix,
)
from linear.domain.cramer import (
    CramerResult,
    format_column_entry_block,
    format_cramer_roots_summary,
    format_determinant_block,
    solve_cramer,
)
from linear.domain.determinant import describe_method_for_size


# =============================================================================
# CRAMER METODU GÖRÜNÜM SINIFI (SALT OKUNUR)
# =============================================================================
class CramerView(BaseView):
    """Determinant hesaplamalarını ve Cramer Metodu adımlarını gösteren salt okunur sekme."""

    # --- Menü meta verisi: Kenar çubuğunda "Cramer Metodu" sekmesini oluşturur ---
    META = ViewMeta(
        "cramer",
        "Cramer Metodu",
        "Δ",
        "A ve C matrislerinin determinantları ve Cramer Metodu ile adım adım kök hesaplamaları (Salt Okunur).",
    )
    PRIMARY_FOCUS = ".view-body"

    # --- Bileşene özel stiller (app.tcss değiştirilmeden burada kapsüllenir) ---
    DEFAULT_CSS = """
    CramerView .cramer-card {
        width: 100%;
        height: auto;
        margin-top: 1;
        padding: 1 2;
        background: $panel 55%;
        border: round $primary 20%;
    }
    CramerView .cramer-card > .section-title {
        margin-top: 0;
        margin-bottom: 1;
    }
    CramerView .cramer-roots-card {
        width: 100%;
        height: auto;
        margin-top: 1;
        padding: 1 2;
        background: $panel 65%;
        border: round $accent 35%;
    }
    CramerView .cramer-roots-card > .section-title {
        margin-top: 0;
        margin-bottom: 1;
        color: $accent;
    }
    """

    # =========================================================================
    # 1. ARAYÜZ İSKELETİ OLUŞTURMA (SALT OKUNUR KARTLAR)
    # =========================================================================
    @override
    def compose_content(self) -> ComposeResult:
        # Üst özet şeridi: aktif boyut ve uygulanacak determinant kuralı
        yield Static("", id="cramer-banner", classes="dimension-banner")

        # Aşama 0: Girilen A ve C matrislerinin [A | C] özeti ve Cramer formülü
        with Vertical(classes="cramer-card"):
            yield Label(
                "0. AŞAMA: GİRİLEN SİSTEM [A | C] VE CRAMER GENEL FORMÜLÜ",
                classes="section-title",
            )
            yield Static("", id="cramer-system-overview", classes="matrix-block")

        # Aşama 1: Katsayılar matrisi A'nın adım adım determinant hesabı
        with Vertical(classes="cramer-card"):
            yield Label(
                "1. AŞAMA: KATSAYILAR MATRİSİ A VE det(A) HESABI",
                classes="section-title",
            )
            yield Static("", id="cramer-det-a", classes="matrix-block")

        # Aşama 2: Her bilinmeyen (x1..x4) için Aᵢ matrisi ve adım adım det(Aᵢ) kartları
        # MAX_SIZE kadar kart önceden oluşturulur; aktif boyuta göre görünürlük ayarlanır.
        for idx in range(MAX_SIZE):
            col_no = idx + 1
            with Vertical(id=f"cramer-ai-card-{idx}", classes="cramer-card"):
                yield Label(
                    f"2.{col_no}. AŞAMA: A{col_no} MATRİSİ VE det(A{col_no}) HESABI (x{col_no} İÇİN)",
                    classes="section-title",
                )
                yield Static("", id=f"cramer-ai-body-{idx}", classes="matrix-block")

        # Aşama 3: Köklerin xᵢ = det(Aᵢ) / det(A) formülü ile son hesabı ve X matrisi
        with Vertical(classes="cramer-roots-card"):
            yield Label(
                "3. AŞAMA: CRAMER FORMÜLÜ İLE KÖK HESABI (xᵢ = det(Aᵢ) / det(A)) VE KÖKLER (X)",
                classes="section-title",
            )
            yield Static("", id="cramer-roots", classes="roots-block")

        # Alt salt okunur bilgi notu
        yield Label(
            "Bu sekme salt okunurdur; Katsayılar Matrisi(A) veya Sonuç Matrisi(C) değiştikçe otomatik güncellenir. (↑/↓ ile kaydırın)",
            classes="muted-note",
        )

    # =========================================================================
    # 2. ODAKLANMA VE KAYDIRMA HAZIRLIĞI
    # =========================================================================
    @override
    def on_mount(self) -> None:
        # Klavye ok tuşları ve PageUp/PageDown ile salt okunur içeriğin kaydırılabilmesini sağlar.
        self.query_one(".view-body", Vertical).can_focus = True

    # =========================================================================
    # 3. SİSTEM GÜNCELLEME DÖNGÜSÜ
    #    A veya C matrisinde her değişiklik olduğunda HomeScreen tarafından çağrılır.
    # =========================================================================
    @override
    def refresh_from_system(self, system: SystemInput) -> None:
        method = describe_method_for_size(system.size)
        self.query_one("#cramer-banner", Static).update(
            f"Aktif Sistem: {system.size}x{system.size}  │  "
            f"Seçili Determinant Kuralı: {method.value}"
        )

        # Önce ham kullanıcı girdileri kesin (Fraction) sayılara ayrıştırılır.
        try:
            linear_system = parse_system(system)
        except SystemInputError as err:
            self._render_input_error(system, err)
            return

        # Girdiler geçerliyse Cramer çözücüsü çalıştırılır ve tüm adımlar ekrana basılır.
        result = solve_cramer(linear_system)
        self._render_result(result)

    # =========================================================================
    # 4. EKSİK / HATALI GİRDİ DURUMU GÖSTERİMİ
    # =========================================================================
    def _render_input_error(self, system: SystemInput, err: SystemInputError) -> None:
        """Eksik veya sayı olmayan hücreler varsa kullanıcıyı yönlendiren mesajı gösterir."""
        issue_lines = [
            f"• {issue.location}: {issue.message}" for issue in err.issues[:8]
        ]
        if len(err.issues) > 8:
            issue_lines.append(f"• ... ve {len(err.issues) - 8} hücre daha")

        error_msg = (
            f"Seçili boyut: {system.size}x{system.size}\n"
            "Cramer Metodu hesaplaması için aşağıdaki hücreleri geçerli sayılarla tamamlayın:\n"
            + "\n".join(issue_lines)
        )
        self.query_one("#cramer-system-overview", Static).update(error_msg)
        self.query_one("#cramer-det-a", Static).update(
            "Tüm A ve C hücreleri tamamlandığında det(A) hesabı adım adım burada gösterilecektir."
        )
        self.query_one("#cramer-roots", Static).update(
            "Girdi tamamlandığında x1..xn kökleri Cramer Metodu ile burada hesaplanacaktır."
        )

        # Eksik girdi durumunda Aᵢ kartlarını gizleyerek ekranı temiz tut.
        for idx in range(MAX_SIZE):
            self.query_one(f"#cramer-ai-card-{idx}", Vertical).display = False

    # =========================================================================
    # 5. GEÇERLİ CRAMER SONUCUNU ADIM ADIM YAZDIRMA
    # =========================================================================
    def _render_result(self, result: CramerResult) -> None:
        """Hesaplanan `CramerResult` nesnesini tüm aşamalarıyla kartlara yerleştirir."""
        n = result.size

        # --- Aşama 0: [A | C] matrisi ve genel Cramer kuralı hatırlatması ---
        augmented = tuple(
            (*row, c_val)
            for row, c_val in zip(result.matrix_a, result.vector_c, strict=True)
        )
        overview_text = (
            f"Boyut: {n}x{n}  ([A | C])\n"
            + render_augmented_matrix(augmented)
            + f"\n\nCramer Kuralı: det(A) ≠ 0 ise her i = 1..{n} için  xᵢ = det(Aᵢ) / det(A)"
        )
        self.query_one("#cramer-system-overview", Static).update(overview_text)

        # --- Aşama 1: det(A) işlem adımları ---
        self.query_one("#cramer-det-a", Static).update(
            format_determinant_block("A", result.det_a)
        )

        # --- Aşama 2: Her Aᵢ matrisi ve det(Aᵢ) işlem adımları ---
        for idx in range(MAX_SIZE):
            card = self.query_one(f"#cramer-ai-card-{idx}", Vertical)
            if idx < n:
                card.display = True
                entry = result.entries[idx]
                self.query_one(f"#cramer-ai-body-{idx}", Static).update(
                    format_column_entry_block(entry, result.det_a.value)
                )
            else:
                card.display = False

        # --- Aşama 3: Kök oranları ve X sonuç matrisi ---
        self.query_one("#cramer-roots", Static).update(
            format_cramer_roots_summary(result)
        )
