"""
Modelagem CAD paramétrica em build123d do Purificador de Água por Gravidade
com dois baldes alimentícios empilháveis, boia mecânica e suporte fura-galão 20L.

Gera os artefatos de engenharia em `dist/`:
  - filtro_montado.step
  - filtro_montado.stl
  - filtro_montado.glb
  - filtro_explodido.glb
  - filtro_com_galao.glb
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from build123d import (
    Axis,
    Box,
    BuildLine,
    BuildPart,
    BuildSketch,
    Color,
    Compound,
    Cylinder,
    Location,
    Locations,
    Mode,
    Part,
    Plane,
    Polyline,
    RegularPolygon,
    Unit,
    extrude,
    export_gltf,
    export_step,
    export_stl,
    fillet,
    insert,
    make_face,
    revolve,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from cad.config import (
    BALDE,
    BOIA,
    CORES,
    EXPLODE,
    GALAO,
    NUM_VELAS,
    TAMPA,
    TORNEIRA,
    VELA,
    posicoes_velas_x,
    raio_externo_balde,
)

DIST_DIR = ROOT_DIR / "dist"


def _color(nome: str) -> Color:
    r, g, b, a = CORES[nome]
    return Color(r, g, b, a)


def _build_balde_base() -> Part:
    """Cria o corpo revolucionado do balde alimentício cônico com borda reforçada."""
    r_base = BALDE.diam_base / 2.0
    r_topo = BALDE.diam_topo / 2.0
    h = BALDE.altura
    t = BALDE.espessura_parede

    h_borda = BALDE.borda_altura
    s_borda = BALDE.borda_salto_radial
    h_anel = BALDE.anel_reforco_alt
    s_anel = BALDE.anel_reforco_salto

    z_borda_inf = h - h_borda
    z_anel1_sup = z_borda_inf - 8.0
    z_anel1_inf = z_anel1_sup - h_anel
    z_anel2_sup = z_anel1_inf - 8.0
    z_anel2_inf = z_anel2_sup - h_anel

    def r_ext(z: float) -> float:
        return r_base + (z / h) * (r_topo - r_base)

    pts = [
        (0.0, 0.0),
        (r_base, 0.0),
        (r_ext(z_anel2_inf), z_anel2_inf),
        (r_ext(z_anel2_inf) + s_anel, z_anel2_inf),
        (r_ext(z_anel2_sup) + s_anel, z_anel2_sup),
        (r_ext(z_anel2_sup), z_anel2_sup),
        (r_ext(z_anel1_inf), z_anel1_inf),
        (r_ext(z_anel1_inf) + s_anel, z_anel1_inf),
        (r_ext(z_anel1_sup) + s_anel, z_anel1_sup),
        (r_ext(z_anel1_sup), z_anel1_sup),
        (r_ext(z_borda_inf), z_borda_inf),
        (r_topo + s_borda, z_borda_inf),
        (r_topo + s_borda, h),
        (r_topo - t, h),
        (r_base - t, t),
        (0.0, t),
    ]

    with BuildPart() as bp:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(*pts, close=True)
            make_face()
        revolve(axis=Axis.Z)
    return bp.part


def build_balde_inferior() -> Part:
    """Balde inferior (reservatório de água filtrada) com furo de 17 mm para a torneira."""
    balde = _build_balde_base()
    z_furo = TORNEIRA.altura_da_base
    r_furo = TORNEIRA.furo_diam / 2.0
    r_parede = raio_externo_balde(z_furo)

    with BuildPart() as bp:
        insert(balde)
        with Locations(Location((r_parede, 0.0, z_furo), (0, 90, 0))):
            Cylinder(radius=r_furo, height=30.0, mode=Mode.SUBTRACT)

    part = bp.part
    part.label = "Balde_Inferior"
    part.color = _color("balde_plastico")
    return part


def build_balde_superior(num_velas: int = NUM_VELAS) -> Part:
    """Balde superior (câmara de entrada) com furos de 13 mm no fundo para as velas."""
    balde = _build_balde_base()
    r_furo = VELA.furo_balde_sup_diam / 2.0

    with BuildPart() as bp:
        insert(balde)
        for x_pos in posicoes_velas_x(num_velas):
            with Locations((x_pos, 0.0, BALDE.espessura_parede / 2.0)):
                Cylinder(radius=r_furo, height=BALDE.espessura_parede + 6.0, mode=Mode.SUBTRACT)

    part = bp.part
    part.label = "Balde_Superior"
    part.color = _color("balde_plastico")
    return part


def build_tampa(
    com_furos_velas: bool = False,
    com_furo_central_galao: bool = False,
    num_velas: int = NUM_VELAS,
    label: str = "Tampa",
) -> Part:
    """Tampa com diâmetro externo de 300 mm, espessura de 3 mm e aba lateral de encaixe."""
    r_ext = TAMPA.diam_externo / 2.0
    r_aba_int = r_ext - TAMPA.aba_espessura
    t = TAMPA.espessura
    h_aba = TAMPA.aba_altura

    pts = [
        (0.0, 0.0),
        (r_aba_int, 0.0),
        (r_aba_int, -h_aba),
        (r_ext, -h_aba),
        (r_ext, t),
        (0.0, t),
    ]

    with BuildPart() as bp:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(*pts, close=True)
            make_face()
        revolve(axis=Axis.Z)

        if com_furos_velas:
            r_furo = TAMPA.furo_vela_diam / 2.0
            for x_pos in posicoes_velas_x(num_velas):
                with Locations((x_pos, 0.0, t / 2.0)):
                    Cylinder(radius=r_furo, height=t + 10.0, mode=Mode.SUBTRACT)

        if com_furo_central_galao:
            with Locations((0.0, 0.0, t / 2.0)):
                Cylinder(radius=32.0, height=t + 10.0, mode=Mode.SUBTRACT)

    part = bp.part
    part.label = label
    part.color = _color("tampa_plastico")
    return part


def build_vela_components(idx: int, x_pos: float, z_piso_interno: float) -> list[Part]:
    """Constrói uma vela filtrante tripla ação com corpo cerâmico, vedação e haste roscada."""
    parts: list[Part] = []

    z_arr_int = z_piso_interno
    z_base_pl = z_arr_int + VELA.espessura_arruela
    z_ceramica = z_base_pl + VELA.altura_base_plastica

    # 1. Corpo cerâmico
    with BuildPart() as bp_cer:
        with Locations((x_pos, 0.0, z_ceramica + VELA.altura_ceramica / 2.0)):
            Cylinder(radius=VELA.diam_ceramica / 2.0, height=VELA.altura_ceramica)
        topo_edges = bp_cer.edges().sort_by(Axis.Z)[-1]
        fillet(topo_edges, radius=10.0)
    cer = bp_cer.part
    cer.label = f"Vela_{idx}_Ceramica"
    cer.color = _color("vela_ceramica")
    parts.append(cer)

    # 2. Base plástica + arruelas de silicone (interna/externa) + porca sextavada
    z_fundo_ext = z_piso_interno - BALDE.espessura_parede
    with BuildPart() as bp_base:
        with Locations((x_pos, 0.0, z_base_pl + VELA.altura_base_plastica / 2.0)):
            Cylinder(radius=VELA.diam_base_plastica / 2.0, height=VELA.altura_base_plastica)
        with Locations((x_pos, 0.0, z_arr_int + VELA.espessura_arruela / 2.0)):
            Cylinder(radius=VELA.diam_arruela / 2.0, height=VELA.espessura_arruela)
        with Locations((x_pos, 0.0, z_fundo_ext - VELA.espessura_arruela / 2.0)):
            Cylinder(radius=VELA.diam_arruela / 2.0, height=VELA.espessura_arruela)
        z_porca_topo = z_fundo_ext - VELA.espessura_arruela
        with BuildSketch(Plane.XY.offset(z_porca_topo - VELA.porca_altura)):
            with Locations((x_pos, 0.0)):
                RegularPolygon(radius=VELA.porca_diam_ext / 2.0, side_count=6)
        extrude(amount=VELA.porca_altura)
        with Locations((x_pos, 0.0, z_fundo_ext)):
            Cylinder(radius=(VELA.diam_haste / 2.0) - 0.1, height=40.0, mode=Mode.SUBTRACT)

    base = bp_base.part
    base.label = f"Vela_{idx}_Base_Vedacao"
    base.color = _color("vela_base_elast")
    parts.append(base)

    # 3. Haste roscada inferior (Ø 12 mm × 35 mm)
    with BuildPart() as bp_haste:
        with Locations((x_pos, 0.0, z_base_pl - VELA.comprimento_haste / 2.0)):
            Cylinder(radius=VELA.diam_haste / 2.0, height=VELA.comprimento_haste)
        with Locations((x_pos, 0.0, z_base_pl - VELA.comprimento_haste / 2.0)):
            Cylinder(radius=3.0, height=VELA.comprimento_haste + 2.0, mode=Mode.SUBTRACT)

    haste = bp_haste.part
    haste.label = f"Vela_{idx}_Haste_Roscada"
    haste.color = _color("vela_haste")
    parts.append(haste)

    return parts


def build_boia_components(x_pos: float, z_ponta_haste: float) -> list[Part]:
    """Constrói a boia mecânica de nível acoplada na extremidade inferior da vela."""
    parts: list[Part] = []

    z_acop_centro = z_ponta_haste - BOIA.acoplador_altura / 2.0 + 4.0
    z_braco = z_ponta_haste - BOIA.acoplador_altura + 6.0
    x_flut = x_pos + BOIA.braco_comprimento
    z_flut_centro = z_braco - BOIA.flutuador_altura / 2.0 + 6.0

    # 1. Acoplador + braço articulado
    with BuildPart() as bp_corpo:
        with Locations((x_pos, 0.0, z_acop_centro)):
            Cylinder(radius=BOIA.acoplador_diam / 2.0, height=BOIA.acoplador_altura)
        with Locations(Location((x_pos + BOIA.braco_comprimento / 2.0, 0.0, z_braco), (0, 90, 0))):
            Cylinder(radius=BOIA.braco_diam / 2.0, height=BOIA.braco_comprimento)
    corpo = bp_corpo.part
    corpo.label = "Boia_Mecanica_Corpo"
    corpo.color = _color("boia_corpo")
    parts.append(corpo)

    # 2. Flutuador cilíndrico azul
    with BuildPart() as bp_flut:
        with Locations((x_flut, 0.0, z_flut_centro)):
            Cylinder(radius=BOIA.flutuador_diam / 2.0, height=BOIA.flutuador_altura)
        fillet(bp_flut.edges(), radius=4.0)
    flut = bp_flut.part
    flut.label = "Boia_Mecanica_Flutuador"
    flut.color = _color("boia_flutuador")
    parts.append(flut)

    return parts


def build_galao_components(z_topo_tampa_sup: float) -> list[Part]:
    """Constrói o suporte plástico de mesa com pino fura-galão + garrafão 20L invertido."""
    parts: list[Part] = []

    # 1. Suporte cônico oco de apoio
    r_sb = GALAO.suporte_diam_base / 2.0
    r_st = GALAO.suporte_diam_topo / 2.0
    h_s = GALAO.suporte_altura
    t_s = GALAO.suporte_espessura
    pts_sup = [
        (r_sb - t_s, 0.0),
        (r_sb, 0.0),
        (r_st, h_s),
        (r_st - t_s, h_s),
        (r_st - t_s, h_s - 10.0),
        (36.0, 14.0),
        (36.0, 0.0),
        (36.0 + t_s, 0.0),
        (36.0 + t_s, 12.0),
        (r_sb - t_s, 0.0),
    ]
    # Perfil simples e robusto de revolução para o suporte
    pts_sup_clean = [
        (34.0, 0.0),
        (r_sb, 0.0),
        (r_st, h_s),
        (r_st - t_s, h_s),
        (r_sb - t_s, t_s),
        (34.0, t_s),
    ]
    with BuildPart() as bp_sup:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(*pts_sup_clean, close=True)
            make_face()
        revolve(axis=Axis.Z)
    suporte = bp_sup.part.moved(Location((0.0, 0.0, z_topo_tampa_sup)))
    suporte.label = "Suporte_Galao_20L"
    suporte.color = _color("suporte_galao")
    parts.append(suporte)

    # 2. Pino fura-galão central
    pts_pino = [
        (0.0, 0.0),
        (36.0, 0.0),
        (36.0, 4.0),
        (GALAO.pino_diam_base / 2.0, 4.0),
        (3.0, GALAO.pino_altura),
        (0.0, GALAO.pino_altura),
    ]
    with BuildPart() as bp_pino:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(*pts_pino, close=True)
            make_face()
        revolve(axis=Axis.Z)
    pino = bp_pino.part.moved(Location((0.0, 0.0, z_topo_tampa_sup)))
    pino.label = "Pino_Fura_Galao"
    pino.color = _color("pino_fura_galao")
    parts.append(pino)

    # 3. Garrafão 20L invertido (pescoço + ombro + corpo nervurado)
    r_g = GALAO.galao_diam / 2.0
    r_p = GALAO.galao_pescoco_diam / 2.0
    z0 = 16.0
    z1 = z0 + GALAO.galao_pescoco_altura
    z2 = z1 + GALAO.galao_altura_ombro
    z3 = z2 + GALAO.galao_altura_corpo
    t_g = 2.5

    pts_galao = [
        (r_p - t_g, z0),
        (r_p, z0),
        (r_p, z1),
        (r_g, z2),
        (r_g, z2 + 75.0),
        (r_g - 4.0, z2 + 85.0),
        (r_g, z2 + 95.0),
        (r_g, z2 + 165.0),
        (r_g - 4.0, z2 + 175.0),
        (r_g, z2 + 185.0),
        (r_g, z3),
        (0.0, z3),
        (0.0, z3 - t_g),
        (r_g - t_g, z3 - t_g),
        (r_g - t_g, z2 + 185.0),
        (r_g - 4.0 - t_g, z2 + 175.0),
        (r_g - t_g, z2 + 165.0),
        (r_g - t_g, z2 + 95.0),
        (r_g - 4.0 - t_g, z2 + 85.0),
        (r_g - t_g, z2 + 75.0),
        (r_g - t_g, z2),
        (r_p - t_g, z1),
    ]
    with BuildPart() as bp_galao:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(*pts_galao, close=True)
            make_face()
        revolve(axis=Axis.Z)
    galao = bp_galao.part.moved(Location((0.0, 0.0, z_topo_tampa_sup)))
    galao.label = "Garrafao_20L"
    galao.color = _color("galao_pet")
    parts.append(galao)

    return parts


def build_torneira_components(dx_extra: float = 0.0) -> list[Part]:
    """Constrói a torneira plástica posicionada a 38 mm da base do balde inferior."""
    parts: list[Part] = []
    z = TORNEIRA.altura_da_base
    r_ext = raio_externo_balde(z) + dx_extra
    r_int = r_ext - BALDE.espessura_parede

    with BuildPart() as bp_sil:
        with Locations(Location((r_ext + TORNEIRA.arruela_espessura / 2.0, 0.0, z), (0, 90, 0))):
            Cylinder(radius=TORNEIRA.arruela_diam / 2.0, height=TORNEIRA.arruela_espessura)
        with Locations(Location((r_int - TORNEIRA.arruela_espessura / 2.0, 0.0, z), (0, 90, 0))):
            Cylinder(radius=TORNEIRA.arruela_diam / 2.0, height=TORNEIRA.arruela_espessura)
        x_porca = r_int - TORNEIRA.arruela_espessura - TORNEIRA.porca_espessura
        with BuildSketch(Plane.YZ.offset(x_porca)):
            with Locations((0.0, z)):
                RegularPolygon(radius=TORNEIRA.porca_diam / 2.0, side_count=6)
        extrude(amount=TORNEIRA.porca_espessura)
        with Locations(Location((r_ext, 0.0, z), (0, 90, 0))):
            Cylinder(radius=(TORNEIRA.rosca_diam / 2.0) - 0.1, height=45.0, mode=Mode.SUBTRACT)

    sil = bp_sil.part
    sil.label = "Torneira_Vedacao_Silicone"
    sil.color = _color("silicone")
    parts.append(sil)

    x_flange_ini = r_ext + TORNEIRA.arruela_espessura
    x_corpo_fim = x_flange_ini + TORNEIRA.flange_espessura + TORNEIRA.corpo_comprimento
    x_bico = x_corpo_fim - 10.0
    x_castelo = x_flange_ini + TORNEIRA.flange_espessura + 24.0

    with BuildPart() as bp_corpo:
        with Locations(Location((r_ext - TORNEIRA.rosca_comprimento / 2.0 + 4.0, 0.0, z), (0, 90, 0))):
            Cylinder(radius=TORNEIRA.rosca_diam / 2.0, height=TORNEIRA.rosca_comprimento + 8.0)
        with Locations(Location((x_flange_ini + TORNEIRA.flange_espessura / 2.0, 0.0, z), (0, 90, 0))):
            Cylinder(radius=TORNEIRA.flange_diam / 2.0, height=TORNEIRA.flange_espessura)
        with Locations(Location((x_flange_ini + TORNEIRA.flange_espessura + TORNEIRA.corpo_comprimento / 2.0, 0.0, z), (0, 90, 0))):
            Cylinder(radius=TORNEIRA.corpo_diam / 2.0, height=TORNEIRA.corpo_comprimento)
        with Locations((x_bico, 0.0, z - TORNEIRA.bico_comprimento / 2.0)):
            Cylinder(radius=TORNEIRA.bico_diam / 2.0, height=TORNEIRA.bico_comprimento)
        with Locations((x_castelo, 0.0, z + TORNEIRA.castelo_altura / 2.0)):
            Cylinder(radius=TORNEIRA.castelo_diam / 2.0, height=TORNEIRA.castelo_altura)

    corpo = bp_corpo.part
    corpo.label = "Torneira_Corpo_Grafite"
    corpo.color = _color("torneira_corpo")
    parts.append(corpo)

    z_alav = z + TORNEIRA.castelo_altura + TORNEIRA.alavanca_espessura / 2.0
    with BuildPart() as bp_alav:
        with Locations((x_castelo, 0.0, z + TORNEIRA.castelo_altura)):
            Cylinder(radius=6.0, height=8.0)
        with Locations((x_castelo + TORNEIRA.alavanca_comprimento / 2.0 - 6.0, 0.0, z_alav)):
            Box(TORNEIRA.alavanca_comprimento, TORNEIRA.alavanca_largura, TORNEIRA.alavanca_espessura)

    alav = bp_alav.part
    alav.label = "Torneira_Alavanca_Azul"
    alav.color = _color("torneira_alavanca")
    parts.append(alav)

    return parts


def build_assembly(
    exploded: bool = False,
    num_velas: int = NUM_VELAS,
    com_boia: bool = BOIA.incluir_padrao,
    com_galao: bool = False,
) -> Compound:
    """Constrói a montagem completa (fechada, explodida ou completa com galão 20L)."""
    dz_tampa_apoio = EXPLODE.tampa_apoio_dz if exploded else 0.0
    dz_balde_sup = EXPLODE.balde_sup_dz if exploded else 0.0
    dz_velas = EXPLODE.velas_dz if exploded else 0.0
    dz_tampa_sup = EXPLODE.tampa_sup_dz if exploded else 0.0
    dz_boia = EXPLODE.boia_dz if exploded else 0.0
    dx_torneira = EXPLODE.torneira_dx if exploded else 0.0

    z_balde_inf = 0.0
    z_tampa_apoio = BALDE.altura + dz_tampa_apoio
    z_balde_sup = BALDE.altura + TAMPA.espessura + dz_balde_sup
    z_piso_velas = BALDE.altura + TAMPA.espessura + BALDE.espessura_parede + dz_velas
    z_tampa_sup = BALDE.altura + TAMPA.espessura + BALDE.altura + dz_tampa_sup

    children: list[Part] = []

    # 1. Balde inferior + Torneira
    children.append(build_balde_inferior().moved(Location((0.0, 0.0, z_balde_inf))))
    children.extend(build_torneira_components(dx_extra=dx_torneira))

    # 2. Tampa de apoio intermediária (furos 20 mm)
    t_apoio = build_tampa(com_furos_velas=True, num_velas=num_velas, label="Tampa_Apoio_Intermediaria")
    children.append(t_apoio.moved(Location((0.0, 0.0, z_tampa_apoio))))

    # 3. Balde superior (furos 13 mm)
    children.append(build_balde_superior(num_velas=num_velas).moved(Location((0.0, 0.0, z_balde_sup))))

    # 4. Velas filtrantes + Boia mecânica opcional
    xs = posicoes_velas_x(num_velas)
    for i, x_pos in enumerate(xs, start=1):
        children.extend(build_vela_components(idx=i, x_pos=x_pos, z_piso_interno=z_piso_velas))

    if com_boia and xs:
        z_ponta_haste_nom = (
            BALDE.altura + TAMPA.espessura + BALDE.espessura_parede + VELA.espessura_arruela
            - VELA.comprimento_haste
        )
        children.extend(build_boia_components(x_pos=xs[0], z_ponta_haste=z_ponta_haste_nom + dz_boia))

    # 5. Tampa superior (+ suporte fura-galão + garrafão 20L opcional)
    t_sup = build_tampa(
        com_furos_velas=False,
        com_furo_central_galao=com_galao,
        label="Tampa_Superior",
    )
    children.append(t_sup.moved(Location((0.0, 0.0, z_tampa_sup))))

    if com_galao:
        children.extend(build_galao_components(z_topo_tampa_sup=z_tampa_sup + TAMPA.espessura))

    if com_galao:
        label = "Filtro_Gravidade_Com_Galao_20L"
    elif exploded:
        label = "Filtro_Gravidade_Explodido"
    else:
        label = "Filtro_Gravidade_Montado"
    return Compound(label=label, children=children)


def validar_topologia(assembly: Compound) -> None:
    """Verifica validade topológica de todos os sólidos da montagem."""
    solids = assembly.solids()
    assert len(solids) > 0, "Nenhum sólido encontrado na montagem."
    invalidos = [i for i, s in enumerate(solids) if not s.is_valid]
    if invalidos:
        raise RuntimeError(f"Sólidos com erro de topologia: {invalidos}")
    print(f"  [OK] {assembly.label}: {len(solids)} sólidos válidos (sem erros de topologia).")


def main() -> None:
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    print("Construindo montagem fechada com boia (mm)...")
    montado = build_assembly(exploded=False, num_velas=NUM_VELAS, com_boia=True, com_galao=False)
    validar_topologia(montado)

    print("Construindo montagem explodida (eixo Z)...")
    explodido = build_assembly(exploded=True, num_velas=NUM_VELAS, com_boia=True, com_galao=False)
    validar_topologia(explodido)

    print("Construindo montagem completa com suporte + garrafão 20L...")
    com_galao = build_assembly(exploded=False, num_velas=NUM_VELAS, com_boia=True, com_galao=True)
    validar_topologia(com_galao)

    step_path = DIST_DIR / "filtro_montado.step"
    stl_path = DIST_DIR / "filtro_montado.stl"
    glb_montado_path = DIST_DIR / "filtro_montado.glb"
    glb_explodido_path = DIST_DIR / "filtro_explodido.glb"
    glb_galao_path = DIST_DIR / "filtro_com_galao.glb"

    export_step(montado, str(step_path))
    export_stl(montado, str(stl_path), tolerance=0.1, angular_tolerance=0.2)
    export_gltf(montado, str(glb_montado_path), unit=Unit.MM, binary=True, linear_deflection=0.15, angular_deflection=0.2)
    export_gltf(explodido, str(glb_explodido_path), unit=Unit.MM, binary=True, linear_deflection=0.15, angular_deflection=0.2)
    export_gltf(com_galao, str(glb_galao_path), unit=Unit.MM, binary=True, linear_deflection=0.18, angular_deflection=0.22)

    for p in (step_path, stl_path, glb_montado_path, glb_explodido_path, glb_galao_path):
        size_kb = os.path.getsize(p) / 1024.0
        print(f"  -> {p.relative_to(ROOT_DIR)} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
