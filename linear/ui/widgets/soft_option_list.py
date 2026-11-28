"""Yumuşak görünümlü, ok tuşlarıyla gezilen seçenek listesi tabanı."""

from textual.widgets import OptionList


class SoftOptionList(OptionList):
    """Kenarlıksız, sakin vurgu renklerine sahip `OptionList`.

    ↑/↓ ile gezinilir, Enter ile seçilir. Menü ve eylem listeleri bu
    sınıftan türetilir; böylece tüm listeler tutarlı görünür.
    """

    DEFAULT_CSS = """
    SoftOptionList {
        height: auto;
        max-height: 100%;
        padding: 0;
        border: none;
        background: transparent;
        scrollbar-size-vertical: 1;

        &:focus {
            border: none;
            background-tint: $foreground 0%;
        }
        & > .option-list--option-highlighted {
            background: $primary 12%;
            color: $text;
        }
        &:focus > .option-list--option-highlighted {
            background: $primary 30%;
            color: $text;
            text-style: bold;
        }
        & > .option-list--option-hover {
            background: $primary 8%;
        }
    }
    """
