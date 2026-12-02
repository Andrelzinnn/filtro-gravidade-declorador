"""
Renderizador headless de vistas técnicas PNG a partir dos modelos CAD gerados
pelo `build123d` / `trimesh` (sem necessidade de servidor X11 ou GPU física).

Gera em `docs/renders/`:
  - vista_isometrica.png
  - corte_transversal.png
  - vista_explodida.png
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh

from build123d import Box, Compound, Location, Part, Unit, export_gltf

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from cad.config import BALDE, NUM_VELAS, TAMPA, TORNEIRA, VELA
from cad.filtro import build_assembly

DIST_DIR = ROOT_DIR / "dist"
RENDERS_DIR = ROOT_DIR / "docs" / "renders"


def gerar_glb_corte(destino: Path) -> None:
    """Gera um corte transversal B-rep real (plano Y = 0) da montagem fechada."""
    montado = build_assembly(exploded=False, num_velas=NUM_VELAS)
    # Caixa de corte removendo a metade frontal (Y < 0)
    caixa_corte = Box(1200.0, 600.0, 1400.0).moved(Location((0.0, -300.0, 400.0)))

    cortados = []
    for child in montado.children:
        sec = child - caixa_corte
        if sec is not None and len(sec.solids()) > 0:
            sec.label = child.label
            sec.color = child.color
            cortados.append(sec)

    comp_corte = Compound(label="Filtro_Gravidade_Corte_XZ", children=cortados)
    export_gltf(
        comp_corte,
        str(destino),
        unit=Unit.MM,
        binary=True,
        linear_deflection=0.25,
        angular_deflection=0.25,
    )


def _extrair_triangulos_coloridos(glb_path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Carrega um arquivo GLB com trimesh e retorna (triângulos Nx3x3 em Z-up mm, cores RGBA Nx4, normais Nx3)."""
    scene = trimesh.load(str(glb_path), force="scene")
    all_tris = []
    all_colors = []
    all_normals = []

    for node_name in scene.graph.nodes_geometry:
        transform, geom_name = scene.graph[node_name]
        mesh = scene.geometry[geom_name].copy()
        mesh.apply_transform(transform)

        # Converte coordenadas glTF (Y-up em metros) para CAD (Z-up em mm)
        verts = mesh.vertices.copy() * 1000.0
        verts_cad = np.column_stack([verts[:, 0], -verts[:, 2], verts[:, 1]])
        tris = verts_cad[mesh.faces]

        # Normais por face
        v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
        normals = np.cross(v1 - v0, v2 - v0)
        norm_len = np.linalg.norm(normals, axis=1, keepdims=True)
        normals = np.divide(normals, np.maximum(norm_len, 1e-9))

        # Extrai cor base PBR do material glTF
        rgba = np.array([0.85, 0.88, 0.92, 1.0], dtype=float)
        mat = getattr(mesh.visual, "material", None)
        if mat is not None:
            base_col = getattr(mat, "baseColorFactor", None)
            if base_col is None:
                base_col = getattr(mat, "main_color", None)
            if base_col is not None:
                arr = np.asarray(base_col, dtype=float)
                if arr.max() > 1.0:
                    arr = arr / 255.0
                if len(arr) == 3:
                    rgba = np.array([arr[0], arr[1], arr[2], 1.0])
                elif len(arr) >= 4:
                    rgba = arr[:4]

        cols = np.tile(rgba, (len(tris), 1))
        all_tris.append(tris)
        all_colors.append(cols)
        all_normals.append(normals)

    return np.vstack(all_tris), np.vstack(all_colors), np.vstack(all_normals)


def _aplicar_iluminacao(
    colors: np.ndarray,
    normals: np.ndarray,
    elev_deg: float,
    azim_deg: float,
) -> np.ndarray:
    """Aplica iluminação Blinn-Phong (luz principal + preenchimento) às faces."""
    el = np.radians(elev_deg)
    az = np.radians(azim_deg)
    view_dir = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
    view_dir /= np.linalg.norm(view_dir)

    light1 = np.array([0.45, -0.55, 0.70])
    light1 /= np.linalg.norm(light1)
    light2 = np.array([-0.60, 0.40, 0.35])
    light2 /= np.linalg.norm(light2)

    # Garante normal apontando para o lado visível da câmera
    flip = np.sum(normals * view_dir, axis=1, keepdims=True) < 0
    n_eff = np.where(flip, -normals, normals)

    diff1 = np.clip(np.sum(n_eff * light1, axis=1, keepdims=True), 0.0, 1.0)
    diff2 = np.clip(np.sum(n_eff * light2, axis=1, keepdims=True), 0.0, 1.0)

    half_v = light1 + view_dir
    half_v /= np.linalg.norm(half_v)
    spec = np.power(np.clip(np.sum(n_eff * half_v, axis=1, keepdims=True), 0.0, 1.0), 24.0) * 0.16

    intensity = 0.36 + 0.54 * diff1 + 0.18 * diff2
    rgb = np.clip(colors[:, :3] * intensity + spec, 0.0, 1.0)
    alpha = np.clip(colors[:, 3:4], 0.85, 1.0)
    return np.hstack([rgb, alpha])


def render_vista(
    glb_path: Path,
    out_png: Path,
    titulo: str,
    subtitulo: str,
    elev: float,
    azim: float,
    notas: list[str],
) -> None:
    """Renderiza uma vista técnica em alta resolução (PNG) com legenda CAD."""
    tris, colors, normals = _extrair_triangulos_coloridos(glb_path)
    shaded = _aplicar_iluminacao(colors, normals, elev, azim)

    fig = plt.figure(figsize=(12, 9), dpi=130, facecolor="#0f172a")
    ax = fig.add_subplot(111, projection="3d", facecolor="#0f172a")
    ax.set_proj_type("ortho")

    poly = Poly3DCollection(tris, facecolors=shaded, edgecolors="none", linewidths=0.0, antialiased=False)
    ax.add_collection3d(poly)

    # Enquadramento proporcional
    pts = tris.reshape(-1, 3)
    mins = pts.min(axis=0)
    maxs = pts.max(axis=0)
    center = (mins + maxs) / 2.0
    span = float(np.max(maxs - mins)) * 0.43

    ax.set_xlim(center[0] - span, center[0] + span)
    ax.set_ylim(center[1] - span, center[1] + span)
    ax.set_zlim(center[2] - span, center[2] + span)
    ax.set_box_aspect([1, 1, 1])
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()

    plt.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.08)

    # Cabeçalho técnico
    fig.text(0.035, 0.945, titulo, color="#f8fafc", fontsize=17, fontweight="bold", family="sans-serif")
    fig.text(0.035, 0.912, subtitulo, color="#38bdf8", fontsize=10.5, family="monospace")

    # Rodapé com especificações técnicas
    nota_txt = "   •   ".join(notas)
    fig.text(0.035, 0.032, nota_txt, color="#94a3b8", fontsize=9.5, family="monospace")
    fig.text(0.965, 0.032, "Unidade: mm  |  build123d CAD", color="#64748b", fontsize=9, ha="right", family="monospace")

    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(out_png), dpi=130, facecolor=fig.get_facecolor())
    plt.close(fig)
    size_kb = os.path.getsize(out_png) / 1024.0
    print(f"  -> {out_png.relative_to(ROOT_DIR)} ({size_kb:.1f} KB)")


def main() -> None:
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    corte_glb = DIST_DIR / "_corte_temp.glb"

    print("Gerando seção B-rep real (plano XZ) para o corte transversal...")
    gerar_glb_corte(corte_glb)

    print("Renderizando vistas técnicas PNG...")
    render_vista(
        glb_path=DIST_DIR / "filtro_montado.glb",
        out_png=RENDERS_DIR / "vista_isometrica.png",
        titulo="VISTA ISOMÉTRICA — PURIFICADOR POR GRAVIDADE",
        subtitulo="Montagem fechada (2 baldes alimentícios empilháveis + torneira)",
        elev=20.0,
        azim=-48.0,
        notas=[
            f"Baldes: Ø{BALDE.diam_base:.0f}/{BALDE.diam_topo:.0f} × {BALDE.altura:.0f} mm",
            f"Tampas: Ø{TAMPA.diam_externo:.0f} × {TAMPA.espessura:.1f} mm",
            f"Torneira: {TORNEIRA.altura_da_base:.0f} mm da base (Ø{TORNEIRA.furo_diam:.0f} mm)",
        ],
    )

    render_vista(
        glb_path=corte_glb,
        out_png=RENDERS_DIR / "corte_transversal.png",
        titulo="CORTE TRANSVERSAL (SEÇÃO XZ) — MONTAGEM INTERNA",
        subtitulo=f"{NUM_VELAS} Velas Tripla Ação atravessando fundo (Ø{VELA.furo_balde_sup_diam:.0f} mm) e tampa (Ø{TAMPA.furo_vela_diam:.0f} mm)",
        elev=8.0,
        azim=-88.0,
        notas=[
            f"Vela cerâmica: Ø{VELA.diam_ceramica:.0f} × {VELA.altura_ceramica:.0f} mm",
            f"Haste roscada: Ø{VELA.diam_haste:.0f} × {VELA.comprimento_haste:.0f} mm",
            f"Parede balde: {BALDE.espessura_parede:.1f} mm",
        ],
    )

    render_vista(
        glb_path=DIST_DIR / "filtro_explodido.glb",
        out_png=RENDERS_DIR / "vista_explodida.png",
        titulo="VISTA EXPLODIDA (EIXO Z) — ORDEM DE ENCAIXE",
        subtitulo="Separação vertical dos componentes para montagem e vedação",
        elev=18.0,
        azim=-42.0,
        notas=[
            "Tampa Superior → Velas (2×) → Balde Superior → Tampa de Apoio → Balde Inferior + Torneira",
        ],
    )

    if corte_glb.exists():
        corte_glb.unlink()


if __name__ == "__main__":
    main()
