"""Uygulama giriş noktası.

Çalıştırma:
    python -m linear
"""

from linear.app import LinearApp


def main() -> None:
    """Terminal arayüzünü başlatır."""
    LinearApp().run()


if __name__ == "__main__":
    main()
