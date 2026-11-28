"""Temel arayüz sınıfları ve tanımlayıcılar.

Yeni ekranlar `BaseScreen`, içerik görünümleri `BaseView`, diyaloglar ise
`BaseModal` sınıfından türetilmelidir.
"""

from linear.core.descriptors import KeyHint, KeyHints, ViewMeta
from linear.core.base_view import BaseView
from linear.core.base_screen import BaseScreen
from linear.core.base_modal import BaseModal

__all__ = [
    "BaseModal",
    "BaseScreen",
    "BaseView",
    "KeyHint",
    "KeyHints",
    "ViewMeta",
]
