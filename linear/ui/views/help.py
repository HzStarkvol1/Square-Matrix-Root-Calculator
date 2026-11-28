"""Yardım / klavye kısayolları görünümü."""

from typing import Final, override

from textual.app import ComposeResult
from textual.containers import Grid
from textual.widgets import Label

from linear.core.base_view import BaseView
from linear.core.descriptors import KeyHint, ViewMeta

SHORTCUTS: Final = (
    KeyHint("↑ / ↓", "Menüde veya matris satırları arasında yukarı / aşağı gezin"),
    KeyHint("← / →", "Boyut seçicide (1x1..4x4) veya matris sütunları arasında gezin"),
    KeyHint("enter", "Seçili boyutu uygula veya sonraki matris hücresine geç"),
    KeyHint("esc", "İçerik alanından sol menüye geri dön"),
    KeyHint("tab", "Sonraki odak alanına geç"),
    KeyHint("q / ctrl+q", "Uygulamadan çık"),
)


class HelpView(BaseView):
    """Klavye kısayollarını iki sütunlu bir tabloda listeler."""

    META = ViewMeta("help", "Yardım", "?", "Klavye ile hızlıca gezinmek için kısayollar.")

    @override
    def compose_content(self) -> ComposeResult:
        yield Label("KISAYOLLAR", classes="section-title")
        with Grid(classes="shortcut-grid"):
            for hint in SHORTCUTS:
                yield Label(hint.key, classes="shortcut-key")
                yield Label(hint.description, classes="shortcut-desc")
