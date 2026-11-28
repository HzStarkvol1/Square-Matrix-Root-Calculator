"""Katsayılar Matrisi (A) giriş görünümü."""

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
    render_text_matrix,
)
from linear.ui.messages import (
    SystemCellUpdated,
    SystemMatrixCleared,
    SystemResetDefaults,
    SystemSizeChanged,
)
from linear.ui.widgets.matrix_cell import MatrixCellInput
from linear.ui.widgets.size_selector import MatrixSizeSelector


class MatrixAView(BaseView):
    """1x1, 2x2, 3x3 ve 4x4 boyutlarını destekleyen A katsayılar matrisi girdi ekranı."""

    META = ViewMeta(
        "matrix-a",
        "Katsayılar Matrisi(A)",
        "▦",
        "AX = C denklem sistemindeki kare katsayılar matrisini (1x1 .. 4x4) girin.",
    )

    def __init__(self) -> None:
        super().__init__()
        self._current_size = 3

    @override
    def compose_content(self) -> ComposeResult:
        yield MatrixSizeSelector(current_size=self._current_size)
        yield Label(
            "HÜCRELER (↑/↓/←/→ ile hücreler arasında gezin, Enter ile sonraki hücreye geçin)",
            classes="section-title",
        )
        with Vertical(id="a-grid", classes="matrix-grid"):
            with Horizontal(classes="matrix-col-headers"):
                yield Label("     ", classes="row-label")
                for col in range(MAX_SIZE):
                    yield Label(
                        f"Sütun {col + 1} (x{col + 1})",
                        id=f"a-col-hdr-{col}",
                        classes="col-header",
                    )
            for row in range(MAX_SIZE):
                with Horizontal(id=f"a-row-{row}", classes="matrix-row"):
                    yield Label(f"Satır {row + 1}", classes="row-label")
                    for col in range(MAX_SIZE):
                        yield MatrixCellInput(
                            MatrixKind.A,
                            row=row,
                            col=col,
                            placeholder=f"a{row + 1}{col + 1}",
                        )
        with Horizontal(classes="preview-row"):
            with Vertical(classes="preview-box"):
                yield Label("A MATRİSİ ÖNİZLEME", classes="section-title")
                yield Static("", id="a-preview", classes="matrix-block")
            with Vertical(classes="preview-box"):
                yield Label("DURUM & İPUCU", classes="section-title")
                yield Static("", id="a-status", classes="status-block")

    @override
    def focus_primary(self) -> None:
        self.query_one(MatrixSizeSelector).focus_active()

    def focus_cell(self, row: int = 0, col: int = 0) -> None:
        """Belirtilen matris hücresine odaklanır."""
        r = max(0, min(row, self._current_size - 1))
        c = max(0, min(col, self._current_size - 1))
        self.query_one(f"#cell-a-{r}-{c}", MatrixCellInput).focus()

    @override
    def refresh_from_system(self, system: SystemInput) -> None:
        self._current_size = system.size
        self.query_one(MatrixSizeSelector).set_active_size(system.size)

        for col in range(MAX_SIZE):
            self.query_one(f"#a-col-hdr-{col}", Label).display = col < system.size

        for row in range(MAX_SIZE):
            row_widget = self.query_one(f"#a-row-{row}", Horizontal)
            row_widget.display = row < system.size
            for col in range(MAX_SIZE):
                cell = self.query_one(f"#cell-a-{row}-{col}", MatrixCellInput)
                cell.display = row < system.size and col < system.size
                target_val = system.a[row][col]
                if cell.value != target_val:
                    cell.value = target_val

        preview_rows = [
            [
                system.a[r][c].strip() or f"a{r + 1}{c + 1}"
                for c in range(system.size)
            ]
            for r in range(system.size)
        ]
        self.query_one("#a-preview", Static).update(
            f"A ({system.size}×{system.size}) =\n"
            + "\n".join(render_text_matrix(preview_rows))
        )
        self.query_one("#a-status", Static).update(self._build_status_text(system))

    def _build_status_text(self, system: SystemInput) -> str:
        empty_cells: list[str] = []
        invalid_cells: list[str] = []
        for r in range(system.size):
            for c in range(system.size):
                val = system.a[r][c].strip()
                if not val:
                    empty_cells.append(f"A[{r + 1},{c + 1}]")
                elif not is_valid_number_text(val):
                    invalid_cells.append(f"A[{r + 1},{c + 1}]")
        lines = [
            f"• Seçili Tür : {system.size}x{system.size} kare matris ({system.size}×{system.size} = {system.size ** 2} hücre)",
            "• Kabul Edilen: tam sayı (3, -2), ondalık (2.5), kesir (7/3)",
        ]
        if invalid_cells:
            lines.append(f"• Hatalı Hücre: {', '.join(invalid_cells)}")
        elif empty_cells:
            lines.append(f"• Boş Hücre   : {', '.join(empty_cells)}")
        else:
            lines.append("• Durum       : Tüm A katsayıları geçerli ✓")
        return "\n".join(lines)

    @on(MatrixSizeSelector.SizeSelected)
    def _on_size_selected(self, event: MatrixSizeSelector.SizeSelected) -> None:
        event.stop()
        self.post_message(SystemSizeChanged(event.size))
        self.focus_cell(0, 0)

    @on(MatrixSizeSelector.ClearRequested)
    def _on_clear(self, event: MatrixSizeSelector.ClearRequested) -> None:
        event.stop()
        self.post_message(SystemMatrixCleared(MatrixKind.A))
        self.focus_cell(0, 0)

    @on(MatrixSizeSelector.ResetRequested)
    def _on_reset(self, event: MatrixSizeSelector.ResetRequested) -> None:
        event.stop()
        self.post_message(SystemResetDefaults())
        self.focus_cell(0, 0)

    @on(MatrixSizeSelector.NavigateDown)
    def _on_nav_down(self, event: MatrixSizeSelector.NavigateDown) -> None:
        event.stop()
        self.focus_cell(0, 0)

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
        r, c = event.row, event.col
        if event.direction == "up":
            if r == 0:
                self.query_one(MatrixSizeSelector).focus_active()
            else:
                self.focus_cell(r - 1, c)
        elif event.direction == "down":
            if r + 1 < n:
                self.focus_cell(r + 1, c)
        elif event.direction == "left":
            if c == 0:
                if r > 0:
                    self.focus_cell(r - 1, n - 1)
                else:
                    self.screen.action_focus_menu()  # type: ignore[attr-defined]
            else:
                self.focus_cell(r, c - 1)
        elif event.direction in {"right", "next"}:
            if c + 1 < n:
                self.focus_cell(r, c + 1)
            elif r + 1 < n:
                self.focus_cell(r + 1, 0)
            elif event.direction == "next":
                self.notify(
                    "A matrisi girişi tamamlandı. Sonuç Matrisi(C) veya Kökler sekmesine geçebilirsiniz.",
                    title="Katsayılar Matrisi (A)",
                )
