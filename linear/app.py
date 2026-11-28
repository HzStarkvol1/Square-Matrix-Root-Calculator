"""Textual uygulama sınıfı."""

from typing import ClassVar, override

from textual.app import App
from textual.binding import Binding
from textual.screen import Screen

from linear.constants import APP_NAME, APP_TAGLINE, DEFAULT_THEME, HORIZONTAL_BREAKPOINTS
from linear.styles.themes import THEMES
from linear.ui.screens.confirm_quit import ConfirmQuitModal
from linear.ui.screens.home import HomeScreen


class LinearApp(App[None]):
    """Linear terminal uygulaması.

    Temaları kaydeder, varsayılan ekranı (`HomeScreen`) açar ve
    çıkış onay akışını yönetir.
    """

    TITLE = APP_NAME
    SUB_TITLE = APP_TAGLINE
    CSS_PATH = "styles/app.tcss"
    ENABLE_COMMAND_PALETTE = False
    HORIZONTAL_BREAKPOINTS = HORIZONTAL_BREAKPOINTS

    BINDINGS: ClassVar = [
        Binding("q", "request_quit", "Çıkış", show=False),
        Binding("ctrl+q", "request_quit", "Çıkış", show=False, priority=True),
    ]

    def on_mount(self) -> None:
        for theme in THEMES:
            self.register_theme(theme)
        self.theme = DEFAULT_THEME

    @override
    def get_default_screen(self) -> Screen:
        return HomeScreen()

    def action_request_quit(self) -> None:
        """Çıkış onay diyaloğunu açar (zaten açıksa tekrar açmaz)."""
        if isinstance(self.screen, ConfirmQuitModal):
            return
        self.push_screen(ConfirmQuitModal(), self._on_quit_answered)

    def _on_quit_answered(self, confirmed: bool | None) -> None:
        if confirmed:
            self.exit()
