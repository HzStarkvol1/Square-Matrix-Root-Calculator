"""Projeler görünümü."""

from typing import override

from textual.app import ComposeResult
from textual.widgets import Label

from linear.core.base_view import BaseView
from linear.core.descriptors import ViewMeta
from linear.ui.widgets.action_list import ActionList


class ProjectsView(BaseView):
    """Proje listesi için yer tutucu görünüm."""

    META = ViewMeta("projects", "Projeler", "◈", "Projelerinizi tek bir yerden görüntüleyin.")
    PRIMARY_FOCUS = "ActionList"

    @override
    def compose_content(self) -> ComposeResult:
        yield Label("PROJELER", classes="section-title")
        yield ActionList(
            [
                "Örnek Proje · Alfa",
                "Örnek Proje · Beta",
                "Örnek Proje · Gama",
            ]
        )
        yield Label("Gerçek proje verileri ilerleyen sürümlerde bağlanacak.", classes="muted-note")
