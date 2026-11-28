"""İçerik alanında gösterilen görünümler için temel sınıf."""

from typing import ClassVar, override

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.css.query import NoMatches
from textual.widgets import Label

from linear.core.descriptors import ViewMeta
from linear.domain.models import SystemInput
from linear.ui.widgets.empty_state import EmptyState


class BaseView(Vertical):
    """Tüm içerik görünümlerinin ortak iskeleti.

    Alt sınıflar:
      * `META` ile başlık/ikon/açıklama tanımlar,
      * `compose_content()` ile gövdeyi oluşturur,
      * `PRIMARY_FOCUS` ile Enter'a basıldığında odaklanılacak widget'ı belirtir.
    """

    META: ClassVar[ViewMeta]
    PRIMARY_FOCUS: ClassVar[str | None] = None

    DEFAULT_CSS = """
    BaseView {
        height: 1fr;
        width: 1fr;
    }
    BaseView > .view-header {
        height: auto;
        padding-bottom: 1;
        border-bottom: solid $primary 20%;
        margin-bottom: 1;
    }
    BaseView .view-title {
        text-style: bold;
        color: $primary;
    }
    BaseView .view-description {
        color: $text-muted;
    }
    BaseView > .view-body {
        height: 1fr;
        overflow-y: auto;
    }
    """

    def __init__(self) -> None:
        super().__init__(id=self.META.view_id, classes="view")

    @override
    def compose(self) -> ComposeResult:
        with Vertical(classes="view-header"):
            yield Label(f"{self.META.icon}  {self.META.label}", classes="view-title")
            if self.META.description:
                yield Label(self.META.description, classes="view-description")
        with Vertical(classes="view-body"):
            yield from self.compose_content()

    def compose_content(self) -> ComposeResult:
        """Görünüm gövdesini oluşturur. Alt sınıflar tarafından ezilmelidir."""
        yield EmptyState()

    def focus_primary(self) -> None:
        """`PRIMARY_FOCUS` seçicisiyle eşleşen widget'a odaklanır (varsa)."""
        if self.PRIMARY_FOCUS is None:
            return
        try:
            self.query(self.PRIMARY_FOCUS).first().focus()
        except NoMatches:
            pass

    def refresh_from_system(self, system: SystemInput) -> None:
        """Paylaşılan denklem sistemi durumu değiştiğinde görünümü günceller."""
