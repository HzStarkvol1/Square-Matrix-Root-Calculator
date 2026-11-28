"""Arayüz bileşenlerini tanımlayan değişmez (immutable) veri tanımlayıcıları.

Bu sınıflar yalnızca görsel meta veri taşır; iş mantığı içermez.
"""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class KeyHint:
    """Alt bilgi çubuğunda gösterilen tek bir klavye ipucu."""

    key: str
    description: str


type KeyHints = tuple[KeyHint, ...]


@dataclass(frozen=True, slots=True)
class ViewMeta:
    """Bir içerik görünümünün menüde ve başlıkta nasıl görüneceğini tanımlar."""

    view_id: str
    label: str
    icon: str = "•"
    description: str = ""

    @property
    def menu_label(self) -> str:
        """Gezinme menüsünde gösterilecek etiket."""
        return f" {self.icon}  {self.label}"
