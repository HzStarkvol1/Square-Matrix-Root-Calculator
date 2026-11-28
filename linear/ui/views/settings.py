"""Ayarlar görünümü."""

from typing import Final, override

from textual import on
from textual.app import ComposeResult
from textual.widgets import Label, OptionList
from textual.widgets.option_list import Option

from linear.core.base_view import BaseView
from linear.core.descriptors import ViewMeta
from linear.ui.widgets.soft_option_list import SoftOptionList

# (tema adı, menüde görünen etiket)
THEME_CHOICES: Final = (
    ("linear-dusk", "Linear Dusk  · koyu, yumuşak"),
    ("linear-dawn", "Linear Dawn  · açık, yumuşak"),
    ("nord", "Nord"),
    ("tokyo-night", "Tokyo Night"),
    ("catppuccin-mocha", "Catppuccin Mocha"),
)


class SettingsView(BaseView):
    """Görünüm tercihleri (tema seçimi) için ayarlar ekranı."""

    META = ViewMeta("settings", "Ayarlar", "◐", "Arayüz tercihlerinizi düzenleyin.")
    PRIMARY_FOCUS = "#theme-list"

    @override
    def compose_content(self) -> ComposeResult:
        yield Label("TEMA", classes="section-title")
        yield SoftOptionList(
            *(Option(f" ◍  {label}", id=name) for name, label in THEME_CHOICES),
            id="theme-list",
        )
        yield Label("Enter ile seçtiğiniz tema anında uygulanır.", classes="muted-note")

    @on(OptionList.OptionSelected, "#theme-list")
    def _apply_theme(self, event: OptionList.OptionSelected) -> None:
        event.stop()
        if event.option_id is None:
            return
        self.app.theme = event.option_id
        self.notify(f"Tema değiştirildi: {event.option_id}", title="Ayarlar")
