"""Paylaşılan denklem sistemi durumunu yöneten mesajlar."""

from textual.message import Message

from linear.domain.models import MatrixKind


class SystemSizeChanged(Message):
    """Kullanıcı matris boyutunu (1x1..4x4) değiştirdiğinde yayınlanır."""

    def __init__(self, size: int) -> None:
        super().__init__()
        self.size = size


class SystemCellUpdated(Message):
    """A veya C matrisindeki bir hücre güncellendiğinde yayınlanır."""

    def __init__(self, kind: MatrixKind, row: int, col: int, value: str) -> None:
        super().__init__()
        self.kind = kind
        self.row = row
        self.col = col
        self.value = value


class SystemMatrixCleared(Message):
    """Belirtilen matris (A veya C) temizlendiğinde yayınlanır."""

    def __init__(self, kind: MatrixKind) -> None:
        super().__init__()
        self.kind = kind


class SystemResetDefaults(Message):
    """Varsayılan örnek değerlere dönüldüğünde yayınlanır."""
