"""Tam ekran görünümler için temel sınıf."""

from typing import ClassVar, override

from textual.app import ComposeResult
from textual.containers import Container
from textual.screen import Screen

from linear.core.descriptors import KeyHints
from linear.ui.widgets.app_header import AppHeader
from linear.ui.widgets.empty_state import EmptyState
from linear.ui.widgets.key_hint_bar import KeyHintBar


class BaseScreen(Screen[None]):
    """Üst başlık + gövde + alt klavye ipucu çubuğundan oluşan ekran iskeleti.

    Alt sınıflar `SCREEN_TITLE`, `HINTS` tanımlar ve `compose_body()` metodunu ezer.
    """

    SCREEN_TITLE: ClassVar[str] = ""
    HINTS: ClassVar[KeyHints] = ()

    @override
    def compose(self) -> ComposeResult:
        yield AppHeader(subtitle=self.SCREEN_TITLE)
        with Container(id="screen-body"):
            yield from self.compose_body()
        yield KeyHintBar(self.HINTS)

    def compose_body(self) -> ComposeResult:
        """Ekran gövdesini oluşturur. Alt sınıflar tarafından ezilmelidir."""
        yield EmptyState()
