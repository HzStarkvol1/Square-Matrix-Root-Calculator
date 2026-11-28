"""1x1, 2x2, 3x3 ve 4x4 matris boyutu seçici bileşeni."""

from typing import ClassVar, override

from textual import events
from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.message import Message
from textual.widgets import Label, Static

from linear.domain.models import SUPPORTED_SIZES


class SizeChip(Static, can_focus=True):
    """Tek satırlık, klavyeyle (`←/→` ve `Enter`) seçilebilen yumuşak etiket butonu."""

    class Pressed(Message):
        """Etiket üzerinde `Enter` veya `Space` tuşuna basıldığında gönderilir."""

        def __init__(self, chip: SizeChip) -> None:
            super().__init__()
            self.chip = chip

    def on_key(self, event: events.Key) -> None:
        if event.key in {"enter", "space"}:
            event.stop()
            event.prevent_default()
            self.post_message(self.Pressed(self))

    def on_click(self, event: events.Click) -> None:
        event.stop()
        self.focus()
        self.post_message(self.Pressed(self))


class MatrixSizeSelector(Horizontal):
    """Ok tuşları (`←/→`) ve `Enter` ile kontrol edilen matris türü seçicisi."""

    DEFAULT_CSS = """
    MatrixSizeSelector {
        height: 1;
        width: 100%;
        margin-bottom: 1;
    }
    MatrixSizeSelector > .size-caption {
        color: $text-muted;
        text-style: bold;
        padding-right: 2;
    }
    MatrixSizeSelector > SizeChip {
        width: auto;
        height: 1;
        margin-right: 1;
        padding: 0 2;
        background: $panel;
        color: $text-muted;
    }
    MatrixSizeSelector > SizeChip.-active-size {
        background: $primary 30%;
        color: $primary;
        text-style: bold;
    }
    MatrixSizeSelector > SizeChip:focus {
        background: $primary;
        color: $background;
        text-style: bold;
    }
    MatrixSizeSelector > .spacer {
        width: 1fr;
    }
    MatrixSizeSelector > SizeChip.action-btn {
        background: $panel 70%;
        color: $accent;
    }
    MatrixSizeSelector > SizeChip.action-btn:focus {
        background: $accent;
        color: $background;
        text-style: bold;
    }
    """

    class SizeSelected(Message):
        """Kullanıcı bir matris boyutu (1..4) seçtiğinde gönderilir."""

        def __init__(self, size: int) -> None:
            super().__init__()
            self.size = size

    class ClearRequested(Message):
        """Kullanıcı matris hücrelerini temizlemek istediğinde gönderilir."""

    class ResetRequested(Message):
        """Kullanıcı örnek matris değerlerini yüklemek istediğinde gönderilir."""

    class NavigateDown(Message):
        """Boyut seçiciden matris hücrelerine (`↓`) geçiş istendiğinde gönderilir."""

    class NavigateMenu(Message):
        """En soldaki seçiciden menüye (`←`) dönüş istendiğinde gönderilir."""

    _BUTTON_ORDER: ClassVar[tuple[str, ...]] = (
        "size-1",
        "size-2",
        "size-3",
        "size-4",
        "btn-reset",
        "btn-clear",
    )

    def __init__(self, current_size: int = 3) -> None:
        super().__init__()
        self._current_size = current_size

    @override
    def compose(self) -> ComposeResult:
        yield Label("MATRİS TÜRÜ:", classes="size-caption")
        for size in SUPPORTED_SIZES:
            classes = "-active-size" if size == self._current_size else ""
            yield SizeChip(
                f"{size}x{size}",
                id=f"size-{size}",
                classes=classes,
            )
        yield Label("", classes="spacer")
        yield SizeChip("Örnek", id="btn-reset", classes="action-btn")
        yield SizeChip("Temizle", id="btn-clear", classes="action-btn")

    def set_active_size(self, size: int) -> None:
        """Aktif boyut vurgusunu günceller."""
        self._current_size = size
        for candidate in SUPPORTED_SIZES:
            btn = self.query_one(f"#size-{candidate}", SizeChip)
            btn.set_class(candidate == size, "-active-size")

    def focus_active(self) -> None:
        """O an seçili olan boyut butonuna odaklanır."""
        self.query_one(f"#size-{self._current_size}", SizeChip).focus()

    def on_size_chip_pressed(self, event: SizeChip.Pressed) -> None:
        event.stop()
        btn_id = event.chip.id or ""
        if btn_id.startswith("size-"):
            size = int(btn_id.removeprefix("size-"))
            self.set_active_size(size)
            self.post_message(self.SizeSelected(size))
        elif btn_id == "btn-clear":
            self.post_message(self.ClearRequested())
        elif btn_id == "btn-reset":
            self.post_message(self.ResetRequested())

    def on_key(self, event: events.Key) -> None:
        """Ok tuşlarıyla boyut butonları arasında ve matris ızgarasına geçiş sağlar."""
        focused = self.app.focused
        if not isinstance(focused, SizeChip) or focused.parent is not self:
            return
        btn_id = focused.id or ""
        if btn_id not in self._BUTTON_ORDER:
            return
        idx = self._BUTTON_ORDER.index(btn_id)
        if event.key == "right":
            event.stop()
            event.prevent_default()
            next_idx = min(idx + 1, len(self._BUTTON_ORDER) - 1)
            self.query_one(f"#{self._BUTTON_ORDER[next_idx]}", SizeChip).focus()
        elif event.key == "left":
            event.stop()
            event.prevent_default()
            if idx == 0:
                self.post_message(self.NavigateMenu())
            else:
                self.query_one(f"#{self._BUTTON_ORDER[idx - 1]}", SizeChip).focus()
        elif event.key == "down":
            event.stop()
            event.prevent_default()
            self.post_message(self.NavigateDown())
