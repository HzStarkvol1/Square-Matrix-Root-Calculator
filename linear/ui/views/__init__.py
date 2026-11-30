"""İçerik görünümleri.

Yeni bir görünüm eklemek için `BaseView`'dan türetin ve `VIEWS` demetine ekleyin;
gezinme menüsü otomatik olarak güncellenir.
"""

from linear.core.base_view import BaseView
from linear.ui.views.cramer import CramerView
from linear.ui.views.determinant import DeterminantView
from linear.ui.views.equations import EquationsView
from linear.ui.views.help import HelpView
from linear.ui.views.inverse import InverseView
from linear.ui.views.matrix_a import MatrixAView
from linear.ui.views.matrix_c import MatrixCView
from linear.ui.views.roots import RootsView
from linear.ui.views.settings import SettingsView
from linear.ui.widgets.responsive_scroll import enable_responsive_scroll

VIEWS: tuple[type[BaseView], ...] = (
    enable_responsive_scroll(MatrixAView),
    enable_responsive_scroll(MatrixCView),
    DeterminantView,
    InverseView,
    enable_responsive_scroll(RootsView),
    enable_responsive_scroll(CramerView),
    enable_responsive_scroll(EquationsView),
    enable_responsive_scroll(SettingsView),
    enable_responsive_scroll(HelpView),
)

__all__ = [
    "VIEWS",
    "CramerView",
    "DeterminantView",
    "EquationsView",
    "HelpView",
    "InverseView",
    "MatrixAView",
    "MatrixCView",
    "RootsView",
    "SettingsView",
]
