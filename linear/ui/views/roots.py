"""Gauss-Jordan yöntemi ile hesaplanan Kökler (X) salt okunur görünümü."""

from typing import override

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Label, Static

from linear.core.base_view import BaseView
from linear.core.descriptors import ViewMeta
from linear.domain import (
    GaussJordanResult,
    SolutionStatus,
    SystemInput,
    SystemInputError,
    format_number,
    format_root_line,
    format_row_operation,
    parse_system,
    render_augmented_matrix,
    render_text_matrix,
    solve,
    variable_names,
)


class RootsView(BaseView):
    """Gauss-Jordan aşamalarını (üst üçgen → köşegen → kökler) gösteren salt okunur görünüm."""

    META = ViewMeta(
        "roots",
        "Kökler",
        "✓",
        "A ve C matrislerinden Gauss-Jordan yöntemiyle (Üst Üçgen → Köşegen → Kökler) hesaplanan X matrisi (Salt Okunur).",
    )
    PRIMARY_FOCUS = ".view-body"

    @override
    def compose_content(self) -> ComposeResult:
        with Horizontal(classes="stage-row"):
            with Vertical(classes="stage-card"):
                yield Label("0. BAŞLANGIÇ GENİŞLETİLMİŞ MATRİS [A | C]", classes="section-title")
                yield Static("", id="gj-augmented", classes="matrix-block")
            with Vertical(classes="stage-card"):
                yield Label("1. AŞAMA: ÜST ÜÇGEN MATRİS (İLERİ YOK ETME)", classes="section-title")
                yield Static("", id="gj-upper", classes="matrix-block")
        with Horizontal(classes="stage-row"):
            with Vertical(classes="stage-card"):
                yield Label("2. AŞAMA: KÖŞEGEN MATRİS (GERİ YOK ETME)", classes="section-title")
                yield Static("", id="gj-diagonal", classes="matrix-block")
            with Vertical(classes="stage-card"):
                yield Label("3. AŞAMA: KÖKLER MATRİSİ (X) VE DEĞİŞKENLER", classes="section-title")
                yield Static("", id="gj-roots", classes="roots-block")
        yield Label("Bulunan değerler salt okunurdur; A veya C güncellendiğinde otomatik yenilenir.", classes="muted-note")

    @override
    def on_mount(self) -> None:
        self.query_one(".view-body", Vertical).can_focus = True

    @override
    def refresh_from_system(self, system: SystemInput) -> None:
        try:
            linear_system = parse_system(system)
        except SystemInputError as err:
            self._render_input_error(system, err)
            return

        result = solve(linear_system)
        self._render_result(result)

    def _render_input_error(self, system: SystemInput, err: SystemInputError) -> None:
        issue_lines = [f"• {issue.location}: {issue.message}" for issue in err.issues[:8]]
        if len(err.issues) > 8:
            issue_lines.append(f"• ... ve {len(err.issues) - 8} hücre daha")
        msg = (
            f"Seçili boyut: {system.size}x{system.size}\n"
            "Hesaplama yapılabilmesi için aşağıdaki hücreleri tamamlayın:\n"
            + "\n".join(issue_lines)
        )
        self.query_one("#gj-augmented", Static).update(msg)
        self.query_one("#gj-upper", Static).update("Girdi tamamlandığında üst üçgen matris burada gösterilecek.")
        self.query_one("#gj-diagonal", Static).update("Girdi tamamlandığında köşegen matris burada gösterilecek.")
        self.query_one("#gj-roots", Static).update("Girdi tamamlandığında x1..xn kökleri burada gösterilecek.")

    def _render_result(self, result: GaussJordanResult) -> None:
        n = result.size
        self.query_one("#gj-augmented", Static).update(
            f"Boyut: {n}x{n}  ([A | C])\n" + render_augmented_matrix(result.augmented)
        )

        upper_ops = (
            ",  ".join(format_row_operation(op) for op in result.upper_operations)
            if result.upper_operations
            else "Matris zaten üst üçgen biçiminde."
        )
        self.query_one("#gj-upper", Static).update(
            render_augmented_matrix(result.upper) + f"\nİşlemler: {upper_ops}"
        )

        if result.status is not SolutionStatus.UNIQUE or result.diagonal is None or result.roots is None:
            status_msg = (
                "Sistem tutarsızdır (0 = c ≠ 0 satırı oluştu); çözüm yoktur."
                if result.status is SolutionStatus.INCONSISTENT
                else "Sistem bağımlı denklemler içeriyor (rank < n); sonsuz çözüm vardır."
            )
            self.query_one("#gj-diagonal", Static).update(f"Köşegen matrise geçilemedi:\n{status_msg}")
            self.query_one("#gj-roots", Static).update(f"Tekil çözüm bulunamadı:\n{status_msg}")
            return

        diag_ops = (
            ",  ".join(format_row_operation(op) for op in result.diagonal_operations)
            if result.diagonal_operations
            else "Üst üçgen matris zaten köşegen biçiminde."
        )
        self.query_one("#gj-diagonal", Static).update(
            render_augmented_matrix(result.diagonal) + f"\nİşlemler: {diag_ops}"
        )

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
        self.query_one("#gj-roots", Static).update(
            "\n".join(x_lines)
            + "\nKökler:  "
            + "   |   ".join(root_lines)
        )
