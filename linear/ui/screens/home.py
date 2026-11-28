"""Kenar çubuğu menüsü + içerik alanından oluşan ana çalışma ekranı."""

from typing import ClassVar, override

from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import ContentSwitcher

from linear.core.base_screen import BaseScreen
from linear.core.base_view import BaseView
from linear.core.descriptors import KeyHint
from linear.domain.models import SystemInput
from linear.ui.messages import (
    SystemCellUpdated,
    SystemMatrixCleared,
    SystemResetDefaults,
    SystemSizeChanged,
)
from linear.ui.views import VIEWS
from linear.ui.widgets.nav_menu import NavMenu


class HomeScreen(BaseScreen):
    """Ana ekran.

    Akış:
      * ↑/↓ menüde gezinir ve içeriği anında önizler,
      * Enter / → içerik alanına odaklanır,
      * Esc / ← menüye geri döner,
      * A ve C matrislerinde yapılan her değişiklik Kökler ve Temsili Denklem
        Sistemi sekmelerine anında yansır.
    """

    SCREEN_TITLE = "Doğrusal Denklem Çözücü (Gauss-Jordan)"
    AUTO_FOCUS = "#nav-menu"
    HINTS = (
        KeyHint("↑/↓/←/→", "Gezin"),
        KeyHint("enter", "Seç / İlerle"),
        KeyHint("esc", "Menü"),
        KeyHint("tab", "Alan değiştir"),
        KeyHint("q", "Çıkış"),
    )

    BINDINGS: ClassVar = [
        Binding("escape", "focus_menu", "Menü", show=False),
        Binding("left", "focus_menu", show=False),
        Binding("right", "focus_content", show=False),
    ]

    def __init__(self) -> None:
        super().__init__()
        self._system = SystemInput()

    @property
    def system_input(self) -> SystemInput:
        """Paylaşılan aktif denklem sistemi girdisi."""
        return self._system

    @override
    def compose_body(self) -> ComposeResult:
        with Horizontal(id="workspace"):
            with Vertical(id="sidebar") as sidebar:
                sidebar.border_title = "Menü"
                yield NavMenu((view.META for view in VIEWS), id="nav-menu")
            with ContentSwitcher(id="content", initial=VIEWS[0].META.view_id):
                for view in VIEWS:
                    yield view()

    def on_mount(self) -> None:
        self._broadcast_system()

    def _broadcast_system(self) -> None:
        for view in self.query(BaseView):
            view.refresh_from_system(self._system)

    @on(SystemSizeChanged)
    def _on_system_size_changed(self, event: SystemSizeChanged) -> None:
        event.stop()
        self._system = self._system.with_size(event.size)
        self._broadcast_system()

    @on(SystemCellUpdated)
    def _on_system_cell_updated(self, event: SystemCellUpdated) -> None:
        event.stop()
        self._system = self._system.with_cell(
            event.kind, event.row, event.col, event.value
        )
        self._broadcast_system()

    @on(SystemMatrixCleared)
    def _on_system_matrix_cleared(self, event: SystemMatrixCleared) -> None:
        event.stop()
        self._system = self._system.cleared(event.kind)
        self._broadcast_system()

    @on(SystemResetDefaults)
    def _on_system_reset_defaults(self, event: SystemResetDefaults) -> None:
        event.stop()
        self._system = self._system.reset_defaults()
        self._broadcast_system()

    @on(NavMenu.OptionHighlighted, "#nav-menu")
    def _preview_view(self, event: NavMenu.OptionHighlighted) -> None:
        if event.option_id and event.option_id != NavMenu.QUIT_ID:
            self.query_one(ContentSwitcher).current = event.option_id

    @on(NavMenu.OptionSelected, "#nav-menu")
    async def _open_view(self, event: NavMenu.OptionSelected) -> None:
        event.stop()
        if event.option_id == NavMenu.QUIT_ID:
            await self.run_action("app.request_quit")
            return
        self.action_focus_content()

    def action_focus_menu(self) -> None:
        """Odağı kenar çubuğundaki menüye taşır."""
        self.query_one(NavMenu).focus()

    def action_focus_content(self) -> None:
        """Odağı o an görünen içerik görünümünün birincil widget'ına taşır."""
        switcher = self.query_one(ContentSwitcher)
        if switcher.current is not None:
            switcher.get_child_by_id(switcher.current, BaseView).focus_primary()
