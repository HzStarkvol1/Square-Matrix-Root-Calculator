"""Ekranın altında klavye kısayollarını gösteren ipucu çubuğu."""

from typing import override

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widgets import Label

from linear.constants import APP_NAME, APP_VERSION
from linear.core.descriptors import KeyHints


class KeyHintBar(Horizontal):
    """`↑/↓ Gezin · enter Seç · esc Geri` biçiminde yumuşak bir alt bilgi çubuğu."""

    DEFAULT_CSS = """
    KeyHintBar {
        dock: bottom;
        height: 1;
        padding: 0 2;
        background: $surface;
    }
    KeyHintBar > .key {
        color: $primary;
        text-style: bold;
    }
    KeyHintBar > .desc {
        color: $text-muted;
    }
    KeyHintBar > .sep {
        color: $text-disabled;
    }
    KeyHintBar > .spacer {
        width: 1fr;
    }
    KeyHintBar > .meta {
        color: $accent;
    }
    """

    def __init__(self, hints: KeyHints) -> None:
        super().__init__()
        self._hints = hints

    @override
    def compose(self) -> ComposeResult:
        for index, hint in enumerate(self._hints):
            if index:
                yield Label(" · ", classes="sep")
            yield Label(hint.key, classes="key")
            yield Label(f" {hint.description}", classes="desc")
        yield Label("", classes="spacer")
        yield Label(f"{APP_NAME} v{APP_VERSION}", classes="meta")
