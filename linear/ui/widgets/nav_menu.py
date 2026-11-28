"""Kenar çubuğundaki ana gezinme menüsü."""

from collections.abc import Iterable
from typing import Final

from textual.widgets.option_list import Option

from linear.core.descriptors import ViewMeta
from linear.ui.widgets.soft_option_list import SoftOptionList


class NavMenu(SoftOptionList):
    """Görünüm tanımlarından (`ViewMeta`) otomatik oluşturulan gezinme menüsü.

    Listenin sonuna her zaman bir ayraç ve "Çıkış" seçeneği eklenir.
    """

    QUIT_ID: Final = "__quit__"

    def __init__(self, items: Iterable[ViewMeta], *, id: str | None = None) -> None:
        options: list[Option | None] = [Option(meta.menu_label, id=meta.view_id) for meta in items]
        options.append(None)
        options.append(Option(" ✕  Çıkış", id=self.QUIT_ID))
        super().__init__(*options, id=id)
