"""Henüz içeriği olmayan alanlar için yer tutucu bileşen."""

from typing import override

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Label


class EmptyState(Vertical):
    """Ortalanmış ikon, başlık ve açıklamadan oluşan boş durum gösterimi."""

    DEFAULT_CSS = """
    EmptyState {
        height: 1fr;
        min-height: 5;
        align: center middle;
    }
    EmptyState > Label {
        width: 100%;
        text-align: center;
    }
    EmptyState > .empty-icon {
        color: $primary 60%;
        text-style: bold;
    }
    EmptyState > .empty-title {
        text-style: bold;
        margin-top: 1;
    }
    EmptyState > .empty-message {
        color: $text-muted;
    }
    """

    def __init__(
        self,
        title: str = "Burada henüz bir şey yok",
        message: str = "İçerik yakında eklenecek.",
        icon: str = "◌",
        *,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(id=id, classes=classes)
        self._title = title
        self._message = message
        self._icon = icon

    @override
    def compose(self) -> ComposeResult:
        yield Label(self._icon, classes="empty-icon")
        yield Label(self._title, classes="empty-title")
        yield Label(self._message, classes="empty-message")
