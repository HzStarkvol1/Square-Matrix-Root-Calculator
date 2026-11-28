"""Uygulama genelinde kullanılan sabit arayüz değerleri."""

from typing import Final

APP_NAME: Final = "Linear"
APP_VERSION: Final = "0.1.0"
APP_TAGLINE: Final = "Terminal çalışma alanınız"

DEFAULT_THEME: Final = "linear-dusk"

# Ekran genişliğine (sütun sayısı) göre Screen'e eklenen CSS sınıfları.
# app.tcss içinde `Screen.-narrow`, `Screen.-wide` şeklinde kullanılır.
HORIZONTAL_BREAKPOINTS: Final = [
    (0, "-narrow"),
    (90, "-normal"),
    (140, "-wide"),
]
