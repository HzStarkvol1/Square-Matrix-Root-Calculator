"""Sonuç Matrisi (C) giriş görünümü."""

from typing import override

from textual import on
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Label, Static

from linear.core.base_view import BaseView
from linear.core.descriptors import ViewMeta
from linear.domain import (
    MAX_SIZE,
    MatrixKind,
    SystemInput,
    is_valid_number_text,
    render_matrix_equation,
    render_text_matrix,
    variable_names,
)
from linear.ui.messages import (
    SystemCellUpdated,
    SystemMatrixCleared,
    SystemResetDefaults,
    SystemSizeChanged,
)
from linear.ui.widgets.matrix_cell import MatrixCellInput
from linear.ui.widgets.size_selector import MatrixSizeSelector


class MatrixCView(BaseView):
    """1x1, 2x2, 3x3 ve 4x4 sistem türleri için C sonuç matrisi girdi ekranı."""

    META = ViewMeta(
        "matrix-c",
        "Sonuç Matrisi(C)",
        "▤",
        "AX = C denklem sistemindeki sonuç matrisini (1x1 .. 4x4 sistem boyutuyla uyumlu) girin.",
    )

    def __init__(self) -> None:
        super().__init__()
        self._current_size = 3

    @override
    def compose_content(self) -> ComposeResult:
        yield MatrixSizeSelector(current_size=self._current_size)
        yield Label(
            "SONUÇ DEĞERLERİ (↑/↓ ile satırlar arasında gezin, Enter ile sonraki satıra geçin)",
            classes="section-title",
        )
        with Vertical(id="c-grid", classes="matrix-grid"):
            with Horizontal(classes="matrix-col-headers"):
                yield Label("     ", classes="row-label")
                yield Label("Sonuç (cᵢ)", classes="col-header")
                yield Label("Karşılık Gelen Denklem Satırı", classes="col-header-wide")
            for row in range(MAX_SIZE):
                with Horizontal(id=f"c-row-{row}", classes="matrix-row"):
                    yield Label(f"Satır {row + 1}", classes="row-label")
                    yield MatrixCellInput(
                        MatrixKind.C,
                        row=row,
                        col=0,
                        placeholder=f"c{row + 1}",
                    )
                    yield Label("", id=f"c-eq-hint-{row}", classes="equation-hint")
        with Horizontal(classes="preview-row"):
            with Vertical(classes="preview-box"):
                yield Label("C MATRİSİ & AX = C EŞLEŞMESİ", classes="section-title")
                yield Static("", id="c-preview", classes="matrix-block")
            with Vertical(classes="preview-box"):
                yield Label("DURUM & İPUCU", classes="section-title")
                yield Static("", id="c-status", classes="status-block")

    @override
    def focus_primary(self) -> None:
        self.query_one(MatrixSizeSelector).focus_active()

    def focus_cell(self, row: int = 0) -> None:
        """Belirtilen C matrisi satır hücresine odaklanır."""
        r = max(0, min(row, self._current_size - 1))
        self.query_one(f"#cell-c-{r}-0", MatrixCellInput).focus()

    @override
    def refresh_from_system(self, system: SystemInput) -> None:
        self._current_size = system.size
        self.query_one(MatrixSizeSelector).set_active_size(system.size)
        vars_ = variable_names(system.size)

        for row in range(MAX_SIZE):
            row_widget = self.query_one(f"#c-row-{row}", Horizontal)
            row_widget.display = row < system.size
            cell = self.query_one(f"#cell-c-{row}-0", MatrixCellInput)
            cell.display = row < system.size
            target_val = system.c[row]
            if cell.value != target_val:
                cell.value = target_val

            hint = self.query_one(f"#c-eq-hint-{row}", Label)
            if row < system.size:
                lhs = " + ".join(
                    f"({system.a[row][col].strip() or f'a{row + 1}{col + 1}'})·{vars_[col]}"
                    for col in range(system.size)
                )
                rhs = system.c[row].strip() or f"c{row + 1}"
                hint.update(f"←  {lhs} = {rhs}")

        a_rows = [
            [
                system.a[r][c].strip() or f"a{r + 1}{c + 1}"
                for c in range(system.size)
            ]
            for r in range(system.size)
        ]
        c_rows = [system.c[r].strip() or f"c{r + 1}" for r in range(system.size)]
        c_only = "\n".join(render_text_matrix([[item] for item in c_rows]))
        eq_preview = render_matrix_equation(a_rows, vars_, c_rows)
        self.query_one("#c-preview", Static).update(
            f"C ({system.size}×1) =\n{c_only}\n\nAX = C ({system.size}x{system.size}) :\n{eq_preview}"
        )
        self.query_one("#c-status", Static).update(self._build_status_text(system))

    def _build_status_text(self, system: SystemInput) -> str:
        empty_cells: list[str] = []
        invalid_cells: list[str] = []
        for r in range(system.size):
            val = system.c[r].strip()
            if not val:
                empty_cells.append(f"C[{r + 1}]")
            elif not is_valid_number_text(val):
                invalid_cells.append(f"C[{r + 1}]")
        lines = [
            f"• Seçili Tür : {system.size}x{system.size} sistem için {system.size}×1 sonuç matrisi (c1..c{system.size})",
            "• Kabul Edilen: tam sayı (4, -1), ondalık (1.5), kesir (5/2)",
        ]
        if invalid_cells:
            lines.append(f"• Hatalı Hücre: {', '.join(invalid_cells)}")
        elif empty_cells:
            lines.append(f"• Boş Hücre   : {', '.join(empty_cells)}")
        else:
            lines.append("• Durum       : Tüm C sonuç değerleri geçerli ✓")
        return "\n".join(lines)

    @on(MatrixSizeSelector.SizeSelected)
    def _on_size_selected(self, event: MatrixSizeSelector.SizeSelected) -> None:
        event.stop()
        self.post_message(SystemSizeChanged(event.size))
        self.focus_cell(0)

    @on(MatrixSizeSelector.ClearRequested)
    def _on_clear(self, event: MatrixSizeSelector.ClearRequested) -> None:
        event.stop()
        self.post_message(SystemMatrixCleared(MatrixKind.C))
        self.focus_cell(0)

    @on(MatrixSizeSelector.ResetRequested)
    def _on_reset(self, event: MatrixSizeSelector.ResetRequested) -> None:
        event.stop()
        self.post_message(SystemResetDefaults())
        self.focus_cell(0)

    @on(MatrixSizeSelector.NavigateDown)
    def _on_nav_down(self, event: MatrixSizeSelector.NavigateDown) -> None:
        event.stop()
        self.focus_cell(0)

    @on(MatrixSizeSelector.NavigateMenu)
    def _on_nav_menu(self, event: MatrixSizeSelector.NavigateMenu) -> None:
        event.stop()
        self.screen.action_focus_menu()  # type: ignore[attr-defined]

    @on(MatrixCellInput.CellChanged)
    def _on_cell_changed(self, event: MatrixCellInput.CellChanged) -> None:
        event.stop()
        self.post_message(
            SystemCellUpdated(event.kind, event.row, event.col, event.value)
        )

    @on(MatrixCellInput.CellNavigate)
    def _on_cell_navigate(self, event: MatrixCellInput.CellNavigate) -> None:
        event.stop()
        n = self._current_size
        r = event.row
        if event.direction == "up":
            if r == 0:
                self.query_one(MatrixSizeSelector).focus_active()
            else:
                self.focus_cell(r - 1)
        elif event.direction in {"down", "right", "next"}:
            if r + 1 < n:
                self.focus_cell(r + 1)
            elif event.direction == "next":
                self.notify(
                    "C matrisi girişi tamamlandı. Kökler sekmesinden Gauss-Jordan çözümünü inceleyebilirsiniz.",
                    title="Sonuç Matrisi (C)",
                )
        elif event.direction == "left":
            self.screen.action_focus_menu()  # type: ignore[attr-defined]
