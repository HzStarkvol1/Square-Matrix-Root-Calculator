"""Katsayılar Matrisi (A) için adım adım Ters Matris (A⁻¹) hesaplama (Salt Okunur) görünümü.

Boyutuna göre uygulanan ters alma yöntemleri:
  * 1x1      : Girdinin çarpmaya göre tersi (A⁻¹ = [1 / a11])
  * 2x2      : Determinant ile 2x2 ters alma formülü (Theorem 2.14)
  * 3x3 ve + : [A | In] → [In | A⁻¹] satır indirgeme yöntemi (Inverse Method)
"""

from typing import override

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Label, Static

from linear.core.descriptors import ViewMeta
from linear.domain import SystemInput, SystemInputError
from linear.domain.inverse import (
    InverseResult,
    calculate_inverse,
    describe_inverse_method_for_size,
    format_inverse_overview,
    format_inverse_steps,
    format_inverse_summary,
)
from linear.domain.matrix_a_parser import parse_matrix_a
from linear.ui.widgets.responsive_scroll import ResponsiveBaseView


# =============================================================================
# MATRİS TERSİ (A^-1) GÖRÜNÜM SINIFI (SALT OKUNUR)
# =============================================================================
class InverseView(ResponsiveBaseView):
    """A matrisinin tersini (A⁻¹), varsa adım adım hesaplayıp gösteren salt okunur sekme."""

    META = ViewMeta(
        "inverse",
        "A^-1",
        "↺",
        "Katsayılar Matrisi (A) için boyutuna uygun kural ile adım adım ters matris (A⁻¹) hesabı (Salt Okunur).",
    )
    PRIMARY_FOCUS = ".view-body"

    DEFAULT_CSS = """
    InverseView .inv-card {
        width: auto;
        min-width: 100%;
        height: auto;
        margin-top: 1;
        padding: 1 2;
        background: $panel 55%;
        border: round $primary 20%;
    }
    InverseView .inv-card > .section-title {
        margin-top: 0;
        margin-bottom: 1;
    }
    InverseView .inv-result-card {
        width: auto;
        min-width: 100%;
        height: auto;
        margin-top: 1;
        padding: 1 2;
        background: $panel 65%;
        border: round $accent 35%;
    }
    InverseView .inv-result-card > .section-title {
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
        # Üst özet şeridi: aktif boyut ve uygulanacak ters alma yöntemi
        yield Static("", id="inv-banner", classes="dimension-banner")

        # Kart 1: Girilen A matrisi ve uygulanan ters alma kuralı
        with Vertical(classes="inv-card"):
            yield Label(
                "1. AŞAMA: GİRİLEN A MATRİSİ VE KULLANILAN TERS ALMA YÖNTEMİ",
                classes="section-title",
            )
            yield Static("", id="inv-overview", classes="matrix-block")

        # Kart 2: Boyuta özgü adım adım çözüm (1x1 / Theorem 2.14 / [A | In] → [In | A⁻¹])
        with Vertical(classes="inv-card"):
            yield Label(
                "2. AŞAMA: ADIM ADIM TERS MATRİS (A⁻¹) HESAPLAMASI",
                classes="section-title",
            )
            yield Static("", id="inv-steps", classes="matrix-block")

        # Kart 3: Sonuç A⁻¹ matrisi ve A·A⁻¹ = In doğrulaması (veya tekillik uyarısı)
        with Vertical(classes="inv-result-card"):
            yield Label(
                "3. AŞAMA: SONUÇ — A⁻¹ MATRİSİ VE DOĞRULAMA",
                classes="section-title",
            )
            yield Static("", id="inv-summary", classes="roots-block")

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
        method = describe_inverse_method_for_size(system.size)
        self.query_one("#inv-banner", Static).update(
            f"Aktif Matris: A ({system.size}×{system.size})  │  "
            f"Kullanılan Yöntem: {method.value}"
        )

        # Ters matris yalnızca A matrisine bağlıdır; C boş/hatalı olsa da çalışır.
        try:
            matrix_a = parse_matrix_a(system)
        except SystemInputError as err:
            self._render_input_error(system, err)
            return

        result = calculate_inverse(matrix_a)
        self._render_result(result)

    # =========================================================================
    # 4. EKSİK / HATALI GİRDİ DURUMU GÖSTERİMİ
    # =========================================================================
    def _render_input_error(self, system: SystemInput, err: SystemInputError) -> None:
        """A matrisindeki eksik veya geçersiz hücreleri kullanıcıya açıkça bildirir."""
        method = describe_inverse_method_for_size(system.size)
        issue_lines = [
            f"• {issue.location}: {issue.message}" for issue in err.issues[:8]
        ]
        if len(err.issues) > 8:
            issue_lines.append(f"• ... ve {len(err.issues) - 8} hücre daha")

        error_msg = (
            f"Seçili boyut       : {system.size}×{system.size}\n"
            f"Kullanılacak Yöntem: {method.value}\n\n"
            "A⁻¹ hesaplaması için Katsayılar Matrisi (A) içindeki "
            "aşağıdaki hücreleri geçerli sayılarla tamamlayın:\n"
            + "\n".join(issue_lines)
        )
        self.query_one("#inv-overview", Static).update(error_msg)
        self.query_one("#inv-steps", Static).update(
            "Tüm A matrisi hücreleri geçerli sayılarla doldurulduğunda "
            "adım adım ters alma işlemi burada gösterilecektir."
        )
        self.query_one("#inv-summary", Static).update(
            "A⁻¹ matrisi, A matrisi tamamlandığında hesaplanacaktır."
        )

    # =========================================================================
    # 5. GEÇERLİ TERS MATRİS SONUCUNU YAZDIRMA
    # =========================================================================
    def _render_result(self, result: InverseResult) -> None:
        """Hesaplanan `InverseResult` çıktısını tüm aşamalarıyla kartlara yerleştirir."""
        self.query_one("#inv-overview", Static).update(
            format_inverse_overview(result)
        )
        self.query_one("#inv-steps", Static).update(format_inverse_steps(result))
        self.query_one("#inv-summary", Static).update(format_inverse_summary(result))
