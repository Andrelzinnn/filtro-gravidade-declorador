"""
Gerador paramétrico de gabaritos de furação em escala real 1:1 (mm) para
impressão em folha A4 (PDF) e edição vetorial (SVG).

Lê todas as medidas diretamente de `cad/config.py` e gera em `docs/gabaritos/`:
  - gabarito_furacao_A4.pdf (2 páginas A4 prontas para imprimir em 100%)
  - gabarito_balde_superior.svg
  - gabarito_tampa_apoio.svg
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Rectangle

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from cad.config import BALDE, NUM_VELAS, TAMPA, TORNEIRA, VELA, posicoes_velas_x

GABARITOS_DIR = ROOT_DIR / "docs" / "gabaritos"

# Dimensões exatas de folha A4 em milímetros e polegadas (1 in = 25.4 mm)
A4_W_MM = 210.0
A4_H_MM = 297.0
MM_TO_IN = 1.0 / 25.4


def _setup_a4_figure() -> tuple[plt.Figure, plt.Axes]:
    """Cria figura em escala real 1:1 (coordenadas dos dados = milímetros exatos na folha A4)."""
    fig = plt.figure(figsize=(A4_W_MM * MM_TO_IN, A4_H_MM * MM_TO_IN), dpi=300, facecolor="#ffffff")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], facecolor="#ffffff")
    ax.set_xlim(0.0, A4_W_MM)
    ax.set_ylim(0.0, A4_H_MM)
    ax.set_aspect("equal")
    ax.axis("off")

    # Margem de impressão segura (10 mm)
    ax.add_patch(Rectangle((10.0, 10.0), A4_W_MM - 20.0, A4_H_MM - 20.0, fill=False, ec="#cbd5e1", lw=0.6))
    return fig, ax


def _desenhar_regua_calibracao(ax: plt.Axes, x0: float, y0: float) -> None:
    """Desenha barra de aferição de 50 mm exatos para conferência da escala da impressora."""
    ax.add_patch(Rectangle((x0, y0), 50.0, 6.0, fill=False, ec="#0f172a", lw=1.0))
    for i in range(5):
        if i % 2 == 0:
            ax.add_patch(Rectangle((x0 + i * 10.0, y0), 10.0, 6.0, fc="#0f172a", ec="none"))
    for mm in range(0, 51, 10):
        ax.text(x0 + mm, y0 - 3.5, f"{mm}", ha="center", va="top", fontsize=7, family="monospace", color="#0f172a")
    ax.text(
        x0 + 54.0,
        y0 + 3.0,
        "BARRA DE AFERIÇÃO: 50 mm EXATOS\n(Imprimir em escala 100% / Sem ajustar à página)",
        ha="left",
        va="center",
        fontsize=7.2,
        family="sans-serif",
        color="#334155",
    )


def _desenhar_mira(ax: plt.Axes, cx: float, cy: float, r: float, label: str) -> None:
    """Desenha círculo de furação em escala real com linhas de centro."""
    ax.add_patch(Circle((cx, cy), r, fc="#e0f2fe", ec="#0284c7", lw=1.2))
    ax.add_patch(Circle((cx, cy), 0.9, fc="#0f172a", ec="none"))
    ext = r + 7.0
    ax.plot([cx - ext, cx + ext], [cy, cy], color="#0f172a", lw=0.6, ls="-.")
    ax.plot([cx, cx], [cy - ext, cy + ext], color="#0f172a", lw=0.6, ls="-.")
    ax.text(cx, cy - r - 6.0, label, ha="center", va="top", fontsize=8.5, fontweight="bold", family="monospace", color="#0369a1")


def criar_pagina_balde_superior() -> plt.Figure:
    """Página 1: Gabarito 1:1 do fundo do Balde Superior (furos Ø13 mm)."""
    fig, ax = _setup_a4_figure()
    cx, cy = A4_W_MM / 2.0, 152.0

    # Cabeçalho
    ax.text(16.0, 278.0, "GABARITO DE FURAÇÃO 1:1 — FUNDO DO BALDE SUPERIOR", fontsize=12, fontweight="bold", color="#0f172a")
    ax.text(
        16.0,
        271.5,
        f"Base balde: Ø{BALDE.diam_base:.0f} mm  |  {NUM_VELAS} Velas  |  Espaçamento: {VELA.espacamento:.0f} mm  |  Furos: Ø{VELA.furo_balde_sup_diam:.0f} mm",
        fontsize=8.2,
        family="monospace",
        color="#0369a1",
    )

    # Referência circular do fundo (Ø260 mm — arcos laterais cortam na margem A4, mantendo centro exato)
    ax.add_patch(Circle((cx, cy), BALDE.diam_base / 2.0, fill=False, ec="#94a3b8", lw=0.9, ls="--"))
    ax.add_patch(Circle((cx, cy), (BALDE.diam_base / 2.0) - 20.0, fill=False, ec="#e2e8f0", lw=0.6, ls=":"))

    # Eixos centrais principais
    ax.plot([15.0, A4_W_MM - 15.0], [cy, cy], color="#64748b", lw=0.6, ls="--")
    ax.plot([cx, cx], [35.0, 260.0], color="#64748b", lw=0.6, ls="--")
    ax.text(cx + 2.0, 255.0, "EIXO CENTRAL (Y)", fontsize=7, color="#64748b", family="monospace")

    # Furos das velas (Ø13 mm)
    xs = posicoes_velas_x(NUM_VELAS)
    r_furo = VELA.furo_balde_sup_diam / 2.0
    for i, dx in enumerate(xs, start=1):
        _desenhar_mira(ax, cx + dx, cy, r_furo, f"VELA {i}\nØ{VELA.furo_balde_sup_diam:.0f} mm")

    # Cota de espaçamento entre centros
    if len(xs) == 2:
        y_cota = cy + 28.0
        ax.annotate(
            "",
            xy=(cx + xs[0], y_cota),
            xytext=(cx + xs[1], y_cota),
            arrowprops=dict(arrowstyle="<->", color="#0f172a", lw=0.9),
        )
        ax.plot([cx + xs[0], cx + xs[0]], [cy + r_furo + 2, y_cota + 3], color="#94a3b8", lw=0.5)
        ax.plot([cx + xs[1], cx + xs[1]], [cy + r_furo + 2, y_cota + 3], color="#94a3b8", lw=0.5)
        ax.text(cx, y_cota + 2.5, f"{VELA.espacamento:.0f} mm (centro a centro)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", family="monospace")

    # Instruções e régua de calibração
    ax.text(
        16.0,
        36.0,
        "INSTRUÇÕES: 1) Imprima em A4 escala 100% e confira a barra de 50 mm abaixo. "
        "2) Alinhe o cruzamento central ao centro do fundo do balde superior.\n"
        "3) Marque os centros com punção/caneta e fure em baixa rotação com broca/serra copo de 13 mm.",
        fontsize=7.3,
        color="#334155",
    )
    _desenhar_regua_calibracao(ax, 16.0, 18.0)
    return fig


def criar_pagina_tampa_e_torneira() -> plt.Figure:
    """Página 2: Gabarito 1:1 da Tampa Intermediária (Ø20 mm) + Altura da Torneira (38 mm / Ø17 mm)."""
    fig, ax = _setup_a4_figure()
    cx, cy = A4_W_MM / 2.0, 182.0

    # Cabeçalho
    ax.text(16.0, 278.0, "GABARITO 1:1 — TAMPA DE APOIO + ALTURA DA TORNEIRA", fontsize=12, fontweight="bold", color="#0f172a")
    ax.text(
        16.0,
        271.5,
        f"Tampa: Ø{TAMPA.diam_externo:.0f} mm  |  Furos passagem porca: Ø{TAMPA.furo_vela_diam:.0f} mm  |  Torneira: Ø{TORNEIRA.furo_diam:.0f} mm @ {TORNEIRA.altura_da_base:.0f} mm da base",
        fontsize=8.0,
        family="monospace",
        color="#0369a1",
    )

    # Referência circular da tampa (Ø300 mm)
    ax.add_patch(Circle((cx, cy), TAMPA.diam_externo / 2.0, fill=False, ec="#94a3b8", lw=0.9, ls="--"))
    ax.plot([15.0, A4_W_MM - 15.0], [cy, cy], color="#64748b", lw=0.6, ls="--")
    ax.plot([cx, cx], [115.0, 260.0], color="#64748b", lw=0.6, ls="--")

    xs = posicoes_velas_x(NUM_VELAS)
    r_furo = TAMPA.furo_vela_diam / 2.0
    for i, dx in enumerate(xs, start=1):
        _desenhar_mira(ax, cx + dx, cy, r_furo, f"TAMPA {i}\nØ{TAMPA.furo_vela_diam:.0f} mm")

    if len(xs) == 2:
        y_cota = cy + 30.0
        ax.annotate(
            "",
            xy=(cx + xs[0], y_cota),
            xytext=(cx + xs[1], y_cota),
            arrowprops=dict(arrowstyle="<->", color="#0f172a", lw=0.9),
        )
        ax.text(cx, y_cota + 2.5, f"{VELA.espacamento:.0f} mm", ha="center", va="bottom", fontsize=8.5, fontweight="bold", family="monospace")

    # Gabarito recortável de altura da torneira (parte inferior da página)
    gx0, gy0 = 20.0, 42.0
    gw, gh = 170.0, 62.0
    ax.add_patch(Rectangle((gx0, gy0), gw, gh, fill=False, ec="#0f172a", lw=1.0, ls="--"))
    ax.plot([gx0, gx0 + gw], [gy0, gy0], color="#0f172a", lw=2.0)  # Linha da base (apoiar na bancada)
    ax.text(gx0 + gw / 2.0, gy0 - 4.0, "▲ APOIAR ESTA LINHA NA BASE DO BALDE INFERIOR (0 mm) ▲", ha="center", va="top", fontsize=7.5, fontweight="bold", color="#0f172a")

    tx = gx0 + gw / 2.0
    ty = gy0 + TORNEIRA.altura_da_base
    _desenhar_mira(ax, tx, ty, TORNEIRA.furo_diam / 2.0, f"TORNEIRA Ø{TORNEIRA.furo_diam:.0f} mm")

    # Cota vertical 38 mm
    ax.annotate(
        "",
        xy=(tx + 34.0, gy0),
        xytext=(tx + 34.0, ty),
        arrowprops=dict(arrowstyle="<->", color="#0f172a", lw=0.9),
    )
    ax.plot([tx + 12.0, tx + 38.0], [ty, ty], color="#94a3b8", lw=0.5)
    ax.text(tx + 37.0, gy0 + TORNEIRA.altura_da_base / 2.0, f"{TORNEIRA.altura_da_base:.0f} mm\nda base", ha="left", va="center", fontsize=8.5, fontweight="bold", family="monospace")

    _desenhar_regua_calibracao(ax, 16.0, 18.0)
    return fig


def main() -> None:
    GABARITOS_DIR.mkdir(parents=True, exist_ok=True)
    pdf_path = GABARITOS_DIR / "gabarito_furacao_A4.pdf"
    svg_balde = GABARITOS_DIR / "gabarito_balde_superior.svg"
    svg_tampa = GABARITOS_DIR / "gabarito_tampa_apoio.svg"

    fig1 = criar_pagina_balde_superior()
    fig2 = criar_pagina_tampa_e_torneira()

    fig1.savefig(str(svg_balde), format="svg")
    fig2.savefig(str(svg_tampa), format="svg")

    with PdfPages(str(pdf_path)) as pdf:
        pdf.savefig(fig1)
        pdf.savefig(fig2)

    plt.close(fig1)
    plt.close(fig2)

    for p in (pdf_path, svg_balde, svg_tampa):
        print(f"  -> {p.relative_to(ROOT_DIR)} ({os.path.getsize(p)/1024.0:.1f} KB)")


if __name__ == "__main__":
    main()
