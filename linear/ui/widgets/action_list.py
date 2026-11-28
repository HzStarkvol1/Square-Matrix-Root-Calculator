"""Henüz bağlanmamış eylemleri listeleyen yer tutucu liste."""

from collections.abc import Iterable

from textual.widgets import OptionList
from textual.widgets.option_list import Option

from linear.ui.widgets.soft_option_list import SoftOptionList


class ActionList(SoftOptionList):
    """Enter'a basıldığında "yakında" bildirimi gösteren eylem listesi.

    İleride her seçenek ilgili ekrana / işleve bağlanacaktır.
    """

    def __init__(self, items: Iterable[str], *, id: str | None = None) -> None:
        super().__init__(*(Option(f" ›  {item}") for item in items), id=id)

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        event.stop()
        label = str(event.option.prompt).removeprefix(" ›  ")
        self.notify(f"“{label}” yakında kullanılabilir olacak.", title="Yakında")

