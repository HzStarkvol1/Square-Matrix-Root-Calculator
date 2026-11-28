"""Görevler görünümü."""

from typing import override

from textual.app import ComposeResult
from textual.widgets import Label

from linear.core.base_view import BaseView
from linear.core.descriptors import ViewMeta
from linear.ui.widgets.action_list import ActionList


class TasksView(BaseView):
    """Görev grupları için yer tutucu görünüm."""

    META = ViewMeta("tasks", "Görevler", "✓", "Görevlerinizi duruma göre inceleyin.")
    PRIMARY_FOCUS = "ActionList"

    @override
    def compose_content(self) -> ComposeResult:
        yield Label("DURUMLAR", classes="section-title")
        yield ActionList(
            [
                "Bekleyen görevler",
                "Devam eden görevler",
                "Tamamlanan görevler",
            ]
        )
        yield Label("Görev içerikleri ilerleyen sürümlerde bağlanacak.", classes="muted-note")
