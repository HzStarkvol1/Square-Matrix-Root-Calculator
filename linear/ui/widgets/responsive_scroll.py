"""İçerik alanı için sağa/sola ve yukarı/aşağı duyarlı (responsive) kaydırma bileşeni.

Bu modül mevcut `BaseView`, `HomeScreen` ve `app.tcss` dosyalarında değişiklik
yapmadan tüm içerik görünümlerine yatay (←/→) ve dikey (↑/↓) kaydırma desteği
kazandırır. Geniş matrisler, formüller veya dar terminal ekranları içerik kaybı
olmadan sağa ve sola kaydırılarak eksiksiz okunabilir.
"""

from typing import TypeVar, override

from textual import events
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widget import Widget
from textual.widgets import Input, Label

from linear.core.base_view import BaseView

_HORIZONTAL_STEP = 4
_ViewT = TypeVar("_ViewT", bound=BaseView)


# =============================================================================
# 1. YATAY + DİKEY DUYARLI KAYDIRMA KONTEYNERİ (`Vertical` ALT SINIFI)
#    `Vertical`'dan türediği için mevcut görünümlerdeki
#    `query_one(".view-body", Vertical)` çağrılarıyla %100 uyumludur.
# =============================================================================
class ResponsiveScrollContainer(Vertical):
    """İçeriği ekrana sığmadığında yatay ve dikey kaydırma sağlayan konteyner.

    Klavye davranışları (odak bu konteynerdeyken):
      * `↑` / `↓` / `PageUp` / `PageDown` : Dikey kaydırma
      * `→`                               : Sağa kaydırma
      * `←`                               : Sağa kaydırılmışsa sola kaydırır;
                                            en soldayken (`scroll_x == 0`) menüye döner
      * `Shift+←/→` veya `Ctrl+PgUp/PgDn` : Sayfa genişliğinin yarısı kadar yatay kaydırma
      * `Home` / `End`                    : En başa (sol-üst) veya en sona git
      * `Esc`                             : Her durumda sol menüye geri dön
    """

    DEFAULT_CSS = """
    ResponsiveScrollContainer {
        height: 1fr;
        width: 1fr;
        overflow-x: auto;
        overflow-y: auto;
        scrollbar-size-horizontal: 1;
        scrollbar-size-vertical: 1;
    }
    ResponsiveScrollContainer .matrix-block,
    ResponsiveScrollContainer .roots-block {
        width: auto;
        text-wrap: nowrap;
    }
    ResponsiveScrollContainer .stage-card,
    ResponsiveScrollContainer .preview-box {
        overflow-x: auto;
        scrollbar-size-horizontal: 1;
    }
    ResponsiveScrollContainer > .cramer-card,
    ResponsiveScrollContainer > .cramer-roots-card {
        width: auto;
        min-width: 100%;
    }
    ResponsiveScrollContainer > .muted-note {
        width: 100%;
        text-wrap: wrap;
    }
    """

    def _horizontal_targets(self) -> list[Widget]:
        """Yatay taşma içeren aktif kaydırma hedef(ler)ini döndürür."""
        if self.max_scroll_x > 0:
            return [self]

        nested: list[Widget] = []
        for candidate in self.query(".stage-card, .preview-box"):
            if candidate.display and candidate.max_scroll_x > 0:
                nested.append(candidate)
        return nested

    def scroll_content_horizontally(self, delta: int) -> bool:
        """Taşan içeriği yatayda `delta` sütun kaydırır; hareket olduysa `True` döner."""
        targets = self._horizontal_targets()
        if not targets:
            return False

        moved = False
        for target in targets:
            current_x = target.scroll_x
            if delta > 0 and current_x < target.max_scroll_x:
                next_x = min(target.max_scroll_x, current_x + delta)
                target.scroll_to(x=next_x, animate=False)
                moved = True
            elif delta < 0 and current_x > 0:
                next_x = max(0.0, current_x + delta)
                target.scroll_to(x=next_x, animate=False)
                moved = True
        return moved

    def _reset_horizontal_scroll(self) -> None:
        for target in self._horizontal_targets():
            if target.scroll_x > 0:
                target.scroll_to(x=0, animate=False)

    def _page_horizontal_step(self) -> int:
        return max(8, self.size.width // 2)

    def on_key(self, event: events.Key) -> None:
        """Klavye kısayollarını mevcut girdi ve menü gezinmesini bozmadan işler."""
        focused = self.app.focused
        in_text_input = isinstance(focused, Input)

        # Ctrl+PageUp / Ctrl+PageDown herhangi bir içerik odağındayken yatay sayfa kaydırır.
        if event.key == "ctrl+pagedown":
            if self.scroll_content_horizontally(self._page_horizontal_step()):
                event.stop()
                event.prevent_default()
            return
        if event.key == "ctrl+pageup":
            if self.scroll_content_horizontally(-self._page_horizontal_step()):
                event.stop()
                event.prevent_default()
            return

        # Metin hücresinde (MatrixCellInput) ok tuşları ve Shift+ok tuşlarına müdahale etme.
        if in_text_input:
            return

        # Shift+← / Shift+→ odak içerik içindeyken hızlı yatay kaydırma sağlar.
        if event.key == "shift+right":
            if self.scroll_content_horizontally(self._page_horizontal_step()):
                event.stop()
                event.prevent_default()
            return
        if event.key == "shift+left":
            if self.scroll_content_horizontally(-self._page_horizontal_step()):
                event.stop()
                event.prevent_default()
            return

        # Aşağıdaki tuşlar yalnızca kaydırma konteynerinin kendisi odaklıyken çalışır.
        if not self.has_focus:
            return

        if event.key == "right":
            self.scroll_content_horizontally(_HORIZONTAL_STEP)
            event.stop()
            event.prevent_default()
        elif event.key == "left":
            # Sola kayacak mesafe varsa sola kaydır; en soldaysak HomeScreen menüye dönsün.
            if self.scroll_content_horizontally(-_HORIZONTAL_STEP):
                event.stop()
                event.prevent_default()
        elif event.key == "up":
            self.scroll_up(animate=False)
            event.stop()
            event.prevent_default()
        elif event.key == "down":
            self.scroll_down(animate=False)
            event.stop()
            event.prevent_default()
        elif event.key == "pageup":
            self.scroll_page_up(animate=False)
            event.stop()
            event.prevent_default()
        elif event.key == "pagedown":
            self.scroll_page_down(animate=False)
            event.stop()
            event.prevent_default()
        elif event.key == "home":
            self._reset_horizontal_scroll()
            self.scroll_home(animate=False)
            event.stop()
            event.prevent_default()
        elif event.key == "end":
            self.scroll_end(animate=False)
            event.stop()
            event.prevent_default()


# =============================================================================
# 2. YENİ GÖRÜNÜMLER İÇİN DUYARLI TEMEL SINIF
# =============================================================================
class ResponsiveBaseView(BaseView):
    """`.view-body` alanı yatay ve dikey kaydırılabilen `BaseView` alt sınıfı."""

    DEFAULT_CSS = """
    ResponsiveBaseView > .view-header > .view-description {
        width: 100%;
        text-wrap: wrap;
    }
    """

    @override
    def compose(self) -> ComposeResult:
        with Vertical(classes="view-header"):
            yield Label(f"{self.META.icon}  {self.META.label}", classes="view-title")
            if self.META.description:
                yield Label(self.META.description, classes="view-description")
        with ResponsiveScrollContainer(classes="view-body"):
            yield from self.compose_content()


# =============================================================================
# 3. MEVCUT GÖRÜNÜMLERİ KODUNA DOKUNMADAN YÜKSELTEN SINIF FABRİKASI
#    `issubclass` / `isinstance` ve `DEFAULT_CSS` kalıtımını eksiksiz korur.
# =============================================================================
def enable_responsive_scroll(view_cls: type[_ViewT]) -> type[_ViewT]:
    """Mevcut bir `BaseView` alt sınıfını kaynak kodunu değiştirmeden yatay kaydırılabilir yapar."""
    if issubclass(view_cls, ResponsiveBaseView):
        return view_cls

    @override
    def compose(self: BaseView) -> ComposeResult:
        with Vertical(classes="view-header"):
            yield Label(
                f"{self.META.icon}  {self.META.label}",
                classes="view-title",
            )
            if self.META.description:
                yield Label(
                    self.META.description,
                    classes="view-description",
                )
        with ResponsiveScrollContainer(classes="view-body"):
            yield from self.compose_content()

    responsive_name = f"Responsive{view_cls.__name__}"
    responsive_cls = type(
        responsive_name,
        (view_cls,),
        {
            "__doc__": view_cls.__doc__,
            "DEFAULT_CSS": """
            BaseView > .view-header > .view-description {
                width: 100%;
                text-wrap: wrap;
            }
            """,
            "compose": compose,
        },
    )
    return responsive_cls  # type: ignore[return-value]
