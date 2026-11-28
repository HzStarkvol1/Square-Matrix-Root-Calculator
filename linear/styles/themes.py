"""Göz yormayan, düşük kontrastlı "soft" renk temaları."""

from typing import Final

from textual.theme import Theme

LINEAR_DUSK: Final = Theme(
    name="linear-dusk",
    dark=True,
    primary="#8B9CF7",
    secondary="#B4A7F5",
    accent="#7FD1C7",
    foreground="#D5D8F0",
    background="#1A1B26",
    surface="#20212C",
    panel="#2A2C3D",
    success="#9ECE6A",
    warning="#E0AF68",
    error="#F7768E",
)

LINEAR_DAWN: Final = Theme(
    name="linear-dawn",
    dark=False,
    primary="#5B6BD6",
    secondary="#8A6FD1",
    accent="#2F9C8F",
    foreground="#2E3040",
    background="#F4F3EF",
    surface="#FBFAF7",
    panel="#E8E6F0",
    success="#4E9A5A",
    warning="#C28A2C",
    error="#D2556B",
)

THEMES: Final = (LINEAR_DUSK, LINEAR_DAWN)
