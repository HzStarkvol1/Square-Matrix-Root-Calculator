"""Katsayılar Matrisi (A) için adım adım Determinant hesaplama (Salt Okunur) görünümü.

Bu görünüm, kullanıcının 'Katsayılar Matrisi(A)' sekmesinde girdiği aktif
kare matrisi okur; boyutuna uygun determinant kuralını açıkça belirterek
adım adım determinant hesaplamasını salt okunur kartlar halinde yazdırır.
"""

from typing import override

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Label, Static

from linear.core.descriptors import ViewMeta
from linear.domain import SystemInput, SystemInputError
from linear.domain.determinant import (
    DeterminantResult,
    calculate_determinant,
    describe_method_for_size,
)
from linear.domain.determinant_formatter import (
    format_determinant_overview,
    format_determinant_steps,
    format_determinant_summary,
)
from linear.domain.matrix_a_parser import parse_matrix_a
from linear.ui.widgets.responsive_scroll import ResponsiveBaseView


# =============================================================================
# DETERMINANT GÖRÜNÜM SINIFI (SALT OKUNUR)
# =============================================================================
class DeterminantView(ResponsiveBaseView):
    """A matrisinin determinantını kullanılan kural ile adım adım gösteren salt okunur sekme."""

    META = ViewMeta(
        "determinant",
        "Determinant",
        "◇",
        "Katsayılar Matrisi (A) için boyutuna uygun kural ile adım adım determinant hesaplaması (Salt Okunur).",
    )
    PRIMARY_FOCUS = ".view-body"

    DEFAULT_CSS = """
    DeterminantView .det-card {
        width: auto;
        min-width: 100%;
        height: auto;
        margin-top: 1;
        padding: 1 2;
        background: $panel 55%;
        border: round $primary 20%;
    }
    DeterminantView .det-card > .section-title {
        margin-top: 0;
        margin-bottom: 1;
    }
    DeterminantView .det-result-card {
        width: auto;
        min-width: 100%;
        height: auto;
        margin-top: 1;
        padding: 1 2;
        background: $panel 65%;
        border: round $accent 35%;
    }
    DeterminantView .det-result-card > .section-title {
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
        # Üst özet şeridi: aktif A matrisi boyutu ve uygulanan determinant kuralı
        yield Static("", id="det-banner", classes="dimension-banner")

        # Kart 1: Girilen A matrisi, |A| gösterimi ve seçilen determinant kuralı
        with Vertical(classes="det-card"):
            yield Label(
                "1. AŞAMA: GİRİLEN A MATRİSİ VE KULLANILAN DETERMINANT KURALI",
                classes="section-title",
            )
            yield Static("", id="det-overview", classes="matrix-block")

        # Kart 2: Seçilen kurala göre adım adım determinant hesaplaması
        with Vertical(classes="det-card"):
            yield Label(
                "2. AŞAMA: ADIM ADIM DETERMINANT HESAPLAMASI",
                classes="section-title",
            )
            yield Static("", id="det-steps", classes="matrix-block")

        # Kart 3: Kesin determinant değeri ve tekillik / tersinebilirlik yorumu
        with Vertical(classes="det-result-card"):
            yield Label(
                "3. AŞAMA: DETERMINANT SONUCU (det(A)) VE TEKİLLİK YORUMU",
                classes="section-title",
            )
            yield Static("", id="det-summary", classes="roots-block")

        yield Label(
            "Bu sekme salt okunurdur; Katsayılar Matrisi(A) değiştikçe otomatik güncellenir. "
            "(↑/↓/←/→ ile kaydırın, Esc ile menüye dönün)",
            classes="muted-note",
        )

    # =========================================================================
    # 2. ODAKLANMA VE KAYDIRMA HAZIRLIĞI
    # =========================================================================
    @override
    def on_mount(self) -> None:
        self.query_one(".view-body", Vertical).can_focus = True

    # =========================================================================
    # 3. SİSTEM GÜNCELLEME DÖNGÜSÜ
    # =========================================================================
    @override
    def refresh_from_system(self, system: SystemInput) -> None:
        method = describe_method_for_size(system.size)
        self.query_one("#det-banner", Static).update(
            f"Aktif Matris: A ({system.size}×{system.size})  │  "
            f"Kullanılan Kural: {method.value}"
        )

        # Determinant yalnızca A matrisine bağlıdır; C boş/hatalı olsa da çalışır.
        try:
            matrix_a = parse_matrix_a(system)
        except SystemInputError as err:
            self._render_input_error(system, err)
            return

        result = calculate_determinant(matrix_a)
        self._render_result(result)

    # =========================================================================
    # 4. EKSİK / HATALI GİRDİ DURUMU GÖSTERİMİ
    # =========================================================================
    def _render_input_error(self, system: SystemInput, err: SystemInputError) -> None:
        """A matrisindeki eksik veya geçersiz hücreleri kullanıcıya açıkça bildirir."""
        method = describe_method_for_size(system.size)
        issue_lines = [
            f"• {issue.location}: {issue.message}" for issue in err.issues[:8]
        ]
        if len(err.issues) > 8:
            issue_lines.append(f"• ... ve {len(err.issues) - 8} hücre daha")

        error_msg = (
            f"Seçili boyut     : {system.size}×{system.size}\n"
            f"Kullanılacak Kural: {method.value}\n\n"
            "Determinant hesaplaması için Katsayılar Matrisi (A) içindeki "
            "aşağıdaki hücreleri geçerli sayılarla tamamlayın:\n"
            + "\n".join(issue_lines)
        )
        self.query_one("#det-overview", Static).update(error_msg)
        self.query_one("#det-steps", Static).update(
            "Tüm A matrisi hücreleri geçerli sayılarla doldurulduğunda "
            "adım adım determinant hesabı burada gösterilecektir."
        )
        self.query_one("#det-summary", Static).update(
            "det(A) sonucu A matrisi tamamlandığında hesaplanacaktır."
        )

    # =========================================================================
    # 5. GEÇERLİ DETERMINANT SONUCUNU YAZDIRMA
    # =========================================================================
    def _render_result(self, result: DeterminantResult) -> None:
        """Hesaplanan `DeterminantResult` çıktısını tüm aşamalarıyla kartlara yerleştirir."""
        self.query_one("#det-overview", Static).update(
            format_determinant_overview(result)
        )
        self.query_one("#det-steps", Static).update(format_determinant_steps(result))
        self.query_one("#det-summary", Static).update(
            format_determinant_summary(result)
        )
