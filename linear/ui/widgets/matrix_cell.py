"""Ok tuşları ve Enter ile 2B matris ızgarasında gezinebilen girdi hücresi."""

from textual import events
from textual.message import Message
from textual.widgets import Input

from linear.domain.models import MatrixKind
from linear.domain.numbers import is_valid_number_text


class MatrixCellInput(Input):
    """Tek bir matris elemanını (`aᵢⱼ` veya `cᵢ`) temsil eden girdi alanı.

    Klavye davranışları:
      * `↑` / `↓` : Üst / alt satırdaki hücreye geçer (`row == 0` ise boyut seçiciye çıkar).
      * `←` / `→` : Metnin tamamı seçiliyse veya imleç sınırda ise yan hücreye geçer.
      * `Enter`   : Sonraki hücreye ilerler.
    """

    DEFAULT_CSS = """
    MatrixCellInput {
        width: 14;
        height: 1;
        padding: 0 1;
        border: none;
        background: $panel;
        color: $text;
        text-align: right;
    }
    MatrixCellInput:focus {
        border: none;
        background: $primary 30%;
        color: $text;
        text-style: bold;
    }
    MatrixCellInput.-invalid {
        background: $error 25%;
        color: $error;
    }
    MatrixCellInput.-invalid:focus {
        background: $error 40%;
        color: $text;
    }
    """

    class CellChanged(Message):
        """Hücre metni değiştiğinde gönderilir."""

        def __init__(self, kind: MatrixKind, row: int, col: int, value: str) -> None:
            super().__init__()
            self.kind = kind
            self.row = row
            self.col = col
            self.value = value

    class CellNavigate(Message):
        """Hücreden başka bir yöne (`up`, `down`, `left`, `right`, `next`) geçiş."""

        def __init__(self, row: int, col: int, direction: str) -> None:
            super().__init__()
            self.row = row
            self.col = col
            self.direction = direction

    def __init__(
        self,
        kind: MatrixKind,
        row: int,
        col: int,
        value: str = "",
        placeholder: str = "0",
    ) -> None:
        super().__init__(
            value=value,
            placeholder=placeholder,
            id=f"cell-{kind.value}-{row}-{col}",
            select_on_focus=True,
        )
        self.kind = kind
        self.row = row
        self.col = col
        self._sync_validity(value)

    def _sync_validity(self, text: str) -> None:
        self.set_class(not is_valid_number_text(text), "-invalid")

    def on_input_changed(self, event: Input.Changed) -> None:
        event.stop()
        self._sync_validity(event.value)
        self.post_message(self.CellChanged(self.kind, self.row, self.col, event.value))

    def on_input_submitted(self, event: Input.Submitted) -> None:
        event.stop()
        self.post_message(self.CellNavigate(self.row, self.col, "next"))

    def on_key(self, event: events.Key) -> None:
        all_selected = (
            bool(self.value)
            and self.selection.start == 0
            and self.selection.end == len(self.value)
        )
        if event.key == "up":
            event.stop()
            event.prevent_default()
            self.post_message(self.CellNavigate(self.row, self.col, "up"))
        elif event.key == "down":
            event.stop()
            event.prevent_default()
            self.post_message(self.CellNavigate(self.row, self.col, "down"))
        elif event.key == "left" and (all_selected or self.cursor_position == 0):
            event.stop()
            event.prevent_default()
            self.post_message(self.CellNavigate(self.row, self.col, "left"))
        elif event.key == "right" and (
            all_selected or self.cursor_position >= len(self.value)
        ):
            event.stop()
            event.prevent_default()
            self.post_message(self.CellNavigate(self.row, self.col, "right"))
