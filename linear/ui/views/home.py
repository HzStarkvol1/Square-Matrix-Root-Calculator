"""Ana sayfa görünümü."""

from typing import override

from textual.app import ComposeResult
from textual.containers import Grid
from textual.widgets import Label

from linear.core.base_view import BaseView
from linear.core.descriptors import ViewMeta
from linear.ui.widgets.action_list import ActionList
from linear.ui.widgets.info_card import InfoCard


class HomeView(BaseView):
    """Özet kartları ve hızlı erişim eylemlerini gösterir."""

    META = ViewMeta("home", "Ana Sayfa", "⌂", "Hoş geldiniz — çalışma alanınıza genel bakış.")
    PRIMARY_FOCUS = "ActionList"

    @override
    def compose_content(self) -> ComposeResult:
        with Grid(classes="card-grid"):
            yield InfoCard("Projeler")
            yield InfoCard("Görevler")
            yield InfoCard("Bildirimler")
        yield Label("HIZLI ERİŞİM", classes="section-title")
        yield ActionList(
            [
                "Yeni proje oluştur",
                "Yeni görev ekle",
                "Son etkinlikleri görüntüle",
            ]
        )
