"""Diyalog (modal) pencereleri için temel sınıf."""

from typing import ClassVar, override

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Label


class BaseModal[ResultT](ModalScreen[ResultT]):
    """Ortalanmış, yumuşak kenarlı diyalog iskeleti.

    ←/→ tuşları butonlar arasında gezinir, Enter seçer, Esc iptal eder.
    Alt sınıflar `DIALOG_TITLE`, `DIALOG_MESSAGE` tanımlar ve
    `compose_actions()` ile butonları oluşturur.
    """

    DIALOG_TITLE: ClassVar[str] = ""
    DIALOG_MESSAGE: ClassVar[str] = ""

    BINDINGS: ClassVar = [
        Binding("escape", "cancel", "İptal", show=False),
        Binding("left", "app.focus_previous", show=False),
        Binding("right", "app.focus_next", show=False),
    ]

    DEFAULT_CSS = """
    BaseModal {
        align: center middle;
        background: $background 60%;
    }
    BaseModal > #dialog {
        width: 56;
        max-width: 90%;
        height: auto;
        padding: 1 3;
        background: $surface;
        border: round $primary 60%;
    }
    BaseModal #dialog-title {
        width: 100%;
        text-style: bold;
        color: $primary;
        margin-bottom: 1;
    }
    BaseModal #dialog-message {
        width: 100%;
        color: $text-muted;
        margin-bottom: 1;
    }
    BaseModal #dialog-actions {
        width: 100%;
        height: auto;
        align-horizontal: right;
    }
    BaseModal #dialog-actions > Button {
        margin-left: 2;
        min-width: 12;
    }
    """

    @override
    def compose(self) -> ComposeResult:
        with Vertical(id="dialog"):
            yield Label(self.DIALOG_TITLE, id="dialog-title")
            if self.DIALOG_MESSAGE:
                yield Label(self.DIALOG_MESSAGE, id="dialog-message")
            with Horizontal(id="dialog-actions"):
                yield from self.compose_actions()

    def compose_actions(self) -> ComposeResult:
        """Diyalog butonlarını oluşturur. Alt sınıflar tarafından ezilmelidir."""
        yield from ()

    def action_cancel(self) -> None:
        """Diyaloğu sonuç döndürmeden kapatır."""
        self.dismiss()
