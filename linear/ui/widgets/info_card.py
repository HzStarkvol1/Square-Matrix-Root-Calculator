"""Özet bilgileri göstermek için küçük kart bileşeni."""

from typing import override

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Label


class InfoCard(Vertical):
    """Başlık, değer ve açıklama satırından oluşan statik kart."""

    DEFAULT_CSS = """
    InfoCard {
        height: auto;
        padding: 0 2;
        background: $panel;
        border: round $primary 25%;
    }
    InfoCard > .card-title {
        color: $text-muted;
    }
    InfoCard > .card-value {
        color: $primary;
        text-style: bold;
    }
    InfoCard > .card-caption {
        color: $text-muted;
        text-style: italic;
    }
    """

    def __init__(
        self,
        title: str,
        value: str = "—",
        caption: str = "Henüz veri yok",
        *,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(id=id, classes=classes)
        self._title = title
        self._value = value
        self._caption = caption

    @override
    def compose(self) -> ComposeResult:
        yield Label(self._title, classes="card-title")
        yield Label(self._value, classes="card-value")
        yield Label(self._caption, classes="card-caption")
