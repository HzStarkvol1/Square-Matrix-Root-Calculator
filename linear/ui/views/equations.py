"""Temsili Denklem Sistemi (AX = C ve cebirsel eşitlikler) salt okunur görünümü."""

from typing import override

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Label, Static

from linear.core.base_view import BaseView
from linear.core.descriptors import ViewMeta
from linear.domain import (
    SolutionStatus,
    SystemInput,
    SystemInputError,
    format_number,
    format_numeric_equations,
    format_raw_equations,
    format_symbolic_equations,
    parse_system,
    render_matrix_equation,
    solve,
    variable_names,
)


class EquationsView(BaseView):
    """AX = C matris gösterimini ve boyutuna göre cebirsel denklem sistemini gösteren salt okunur sekme."""

    META = ViewMeta(
        "equations",
        "Temsili Denklem Sistemi",
        "∑",
        "AX = C matris gösterimi ve matris boyutuna göre kurulan cebirsel denklem sistemi (Salt Okunur).",
    )
    PRIMARY_FOCUS = ".view-body"

    @override
    def compose_content(self) -> ComposeResult:
        yield Static("", id="eq-dimension-banner", classes="dimension-banner")
        with Horizontal(classes="stage-row"):
            with Vertical(classes="stage-card"):
                yield Label("1. GENEL MATRİS DENKLEMİ (A · X = C)", classes="section-title")
                yield Static("", id="eq-matrix-form", classes="matrix-block")
            with Vertical(classes="stage-card"):
                yield Label("2. KURULAN CEBİRSEL DENKLEM SİSTEMİ", classes="section-title")
                yield Static("", id="eq-algebraic-system", classes="roots-block")
        with Horizontal(classes="stage-row"):
            with Vertical(classes="stage-card"):
                yield Label("3. SEMBOLİK DENKLEM SİSTEMİ ŞABLONU", classes="section-title")
                yield Static("", id="eq-symbolic-system", classes="matrix-block")
            with Vertical(classes="stage-card"):
                yield Label("4. KÖKLER (X) İLE AX = C DOĞRULAMASI", classes="section-title")
                yield Static("", id="eq-substituted", classes="matrix-block")
        yield Label(
            "Bu sekme salt okunurdur. Katsayılar Matrisi(A) ve Sonuç Matrisi(C) değiştikçe denklemler güncellenir.",
            classes="muted-note",
        )

    @override
    def on_mount(self) -> None:
        self.query_one(".view-body", Vertical).can_focus = True

    @override
    def refresh_from_system(self, system: SystemInput) -> None:
        n = system.size
        vars_ = variable_names(n)
        self.query_one("#eq-dimension-banner", Static).update(
            f"Aktif Sistem Türü: {n}x{n} matris için {n} bilinmeyenli ({', '.join(vars_)}) "
            f"ve {n} denklemli doğrusal denklem sistemi"
        )

        sym_equations = "\n".join(format_symbolic_equations(n))
        self.query_one("#eq-symbolic-system", Static).update(
            f"{n} Bilinmeyenli {n} Denklemli Genel Form:\n{sym_equations}"
        )

        raw_a = [
            [system.a[r][c].strip() or f"a{r + 1}{c + 1}" for c in range(n)]
            for r in range(n)
        ]
        raw_c = [system.c[r].strip() or f"c{r + 1}" for r in range(n)]
        self.query_one("#eq-matrix-form", Static).update(
            f"A({n}×{n}) · X({n}×1) = C({n}×1)\n"
            + render_matrix_equation(raw_a, vars_, raw_c)
        )

        try:
            linear_system = parse_system(system)
        except SystemInputError:
            self.query_one("#eq-algebraic-system", Static).update(
                "\n".join(format_raw_equations(raw_a, raw_c))
                + "\n(Eksik/hatalı hücreler sembolik gösterildi.)"
            )
            self.query_one("#eq-substituted", Static).update(
                "Tüm A ve C hücreleri geçerli birer sayı olduğunda bulunan X kökleriyle "
                "AX = C doğrulaması burada gösterilir."
            )
            return

        algebraic_lines = format_numeric_equations(linear_system.a, linear_system.c)
        self.query_one("#eq-algebraic-system", Static).update(
            f"Katsayılar, Değişkenler ({', '.join(vars_)}) ve Sonuçlar:\n"
            + "\n".join(algebraic_lines)
        )

        result = solve(linear_system)
        if result.status is SolutionStatus.UNIQUE and result.roots is not None:
            num_a = [[format_number(val) for val in row] for row in linear_system.a]
            num_x = [format_number(val) for val in result.roots]
            num_c = [format_number(val) for val in linear_system.c]
            roots_summary = ",  ".join(
                f"{vars_[i]} = {num_x[i]}" for i in range(n)
            )
            self.query_one("#eq-substituted", Static).update(
                render_matrix_equation(num_a, num_x, num_c)
                + f"\nÇözüm: {roots_summary}"
            )
        else:
            status_text = (
                "Sistemin çözümü yoktur (tutarsız sistem)."
                if result.status is SolutionStatus.INCONSISTENT
                else "Sistemin sonsuz çözümü vardır (bağımlı denklemler)."
            )
            self.query_one("#eq-substituted", Static).update(status_text)
