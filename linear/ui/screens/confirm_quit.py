"""Çıkış onay diyaloğu."""

from typing import override

from textual import on
from textual.app import ComposeResult
from textual.widgets import Button

from linear.core.base_modal import BaseModal


class ConfirmQuitModal(BaseModal[bool]):
    """Kullanıcıdan çıkış onayı alan diyalog. `True` → çık, `False` → vazgeç."""

    DIALOG_TITLE = "Çıkmak istiyor musunuz?"
    DIALOG_MESSAGE = "←/→ seç · enter onayla · esc vazgeç"
    AUTO_FOCUS = "#cancel"

    @override
    def compose_actions(self) -> ComposeResult:
        yield Button("Vazgeç", id="cancel", variant="default", flat=True)
        yield Button("Çık", id="confirm", variant="error", flat=True)

    @on(Button.Pressed, "#confirm")
    def _confirm(self) -> None:
        self.dismiss(True)

    @on(Button.Pressed, "#cancel")
    def _cancel(self) -> None:
        self.dismiss(False)

    @override
    def action_cancel(self) -> None:
        self.dismiss(False)
