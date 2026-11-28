"""İçerik görünümleri.

Yeni bir görünüm eklemek için `BaseView`'dan türetin ve `VIEWS` demetine ekleyin;
gezinme menüsü otomatik olarak güncellenir.
"""

from linear.core.base_view import BaseView
from linear.ui.views.equations import EquationsView
from linear.ui.views.help import HelpView
from linear.ui.views.matrix_a import MatrixAView
from linear.ui.views.matrix_c import MatrixCView
from linear.ui.views.roots import RootsView
from linear.ui.views.settings import SettingsView

VIEWS: tuple[type[BaseView], ...] = (
    MatrixAView,
    MatrixCView,
    RootsView,
    EquationsView,
    SettingsView,
    HelpView,
)

__all__ = [
    "VIEWS",
    "EquationsView",
    "HelpView",
    "MatrixAView",
    "MatrixCView",
    "RootsView",
    "SettingsView",
]
