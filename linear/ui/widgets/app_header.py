"""Uygulamanın üst başlık çubuğu."""

from typing import override

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widgets import Label

from linear.constants import APP_NAME, APP_TAGLINE


class AppHeader(Horizontal):
    """Sol tarafta marka, sağ tarafta ekran başlığı gösteren sade başlık."""

    DEFAULT_CSS = """
    AppHeader {
        dock: top;
        height: 1;
        padding: 0 2;
        background: $panel;
    }
    AppHeader > .brand {
        text-style: bold;
        color: $primary;
    }
    AppHeader > .tagline {
        color: $text-muted;
        padding-left: 2;
    }
    AppHeader > .spacer {
        width: 1fr;
    }
    AppHeader > .subtitle {
        color: $accent;
    }
    """

    def __init__(self, subtitle: str = "") -> None:
        super().__init__()
        self._subtitle = subtitle

    @override
    def compose(self) -> ComposeResult:
        yield Label(f"◆ {APP_NAME}", classes="brand")
        yield Label(APP_TAGLINE, classes="tagline")
        yield Label("", classes="spacer")
        yield Label(self._subtitle, classes="subtitle")
