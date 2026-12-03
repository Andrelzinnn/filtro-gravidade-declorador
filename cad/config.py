"""
Parâmetros centrais de engenharia (em milímetros) para o Purificador de Água
por Gravidade com dois baldes alimentícios empilháveis, boia mecânica e
suporte fura-galão 20L opcional.
"""

from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class BucketParams:
    diam_base: float = 260.0          # Diâmetro externo da base (mm)
    diam_topo: float = 295.0          # Diâmetro externo do topo (mm)
    altura: float = 310.0             # Altura total do balde (mm)
    espessura_parede: float = 2.2     # Espessura da parede e fundo (mm)
    borda_altura: float = 12.0        # Altura da borda superior reforçada (mm)
    borda_salto_radial: float = 4.0   # Salto radial da borda superior (mm)
    anel_reforco_alt: float = 4.5     # Altura dos anéis estruturais (mm)
    anel_reforco_salto: float = 2.2   # Salto radial dos anéis estruturais (mm)
    filete_base: float = 6.0          # Raio de concordância na base (mm)


@dataclass(frozen=True)
class LidParams:
    diam_externo: float = 300.0       # Diâmetro externo da tampa (mm)
    espessura: float = 3.0            # Espessura da placa superior (mm)
    aba_altura: float = 16.0          # Altura da aba lateral de encaixe (mm)
    aba_espessura: float = 2.5        # Espessura da aba lateral (mm)
    furo_vela_diam: float = 20.0      # Diâmetro dos furos passantes na tampa de apoio (mm)


@dataclass(frozen=True)
class CandleParams:
    num_velas: int = 2                # Quantidade de velas filtrantes (1 ou 2)
    espacamento: float = 95.0         # Distância centro-a-centro entre velas (mm, >= 80 mm)
    diam_ceramica: float = 58.0       # Diâmetro do corpo cerâmico (mm)
    altura_ceramica: float = 115.0    # Altura do corpo cerâmico (mm)
    diam_base_plastica: float = 62.0  # Diâmetro do colarinho/base plástica (mm)
    altura_base_plastica: float = 14.0
    diam_arruela: float = 38.0        # Diâmetro externo das arruelas de silicone (mm)
    espessura_arruela: float = 3.0    # Espessura das arruelas de silicone (mm)
    diam_haste: float = 12.0          # Diâmetro da haste roscada inferior (mm)
    comprimento_haste: float = 35.0   # Comprimento total da haste inferior (mm)
    porca_diam_ext: float = 22.0      # Diâmetro circunscrito da porca sextavada (mm)
    porca_altura: float = 9.0         # Altura da porca plástica (mm)
    furo_balde_sup_diam: float = 13.0 # Furo no fundo do balde superior (mm)


@dataclass(frozen=True)
class FloatValveParams:
    incluir_padrao: bool = True       # Inclui boia mecânica acoplada na saída da vela
    acoplador_diam: float = 18.0      # Luva rosqueada na ponta da haste da vela (mm)
    acoplador_altura: float = 22.0
    braco_comprimento: float = 42.0   # Braço articulado lateral até o flutuador (mm)
    braco_diam: float = 6.0
    flutuador_diam: float = 36.0      # Cilindro flutuador de bloqueio de nível (mm)
    flutuador_altura: float = 38.0


@dataclass(frozen=True)
class JugStandParams:
    suporte_diam_base: float = 210.0  # Base plástica do suporte fura-galão (mm)
    suporte_diam_topo: float = 175.0
    suporte_altura: float = 58.0
    suporte_espessura: float = 3.5
    pino_diam_base: float = 18.0      # Pino interno fura-galão (mm)
    pino_altura: float = 42.0
    galao_diam: float = 270.0         # Garrafão comercial de 20L (mm)
    galao_altura_corpo: float = 260.0
    galao_altura_ombro: float = 75.0
    galao_pescoco_diam: float = 56.0
    galao_pescoco_altura: float = 48.0


@dataclass(frozen=True)
class TapParams:
    altura_da_base: float = 38.0      # Altura do centro do furo em relação à base (mm)
    furo_diam: float = 17.0           # Diâmetro do furo na parede do balde inferior (mm)
    rosca_diam: float = 16.0          # Diâmetro da rosca interna da torneira (mm)
    rosca_comprimento: float = 24.0   # Comprimento da rosca para dentro do balde (mm)
    flange_diam: float = 34.0         # Diâmetro do flange externo (mm)
    flange_espessura: float = 5.0     # Espessura do flange externo (mm)
    arruela_diam: float = 32.0        # Diâmetro das arruelas de silicone (mm)
    arruela_espessura: float = 3.0    # Espessura das arruelas de silicone (mm)
    porca_diam: float = 28.0          # Diâmetro da porca interna (mm)
    porca_espessura: float = 8.0      # Espessura da porca interna (mm)
    corpo_diam: float = 20.0          # Diâmetro do corpo cilíndrico externo (mm)
    corpo_comprimento: float = 58.0   # Comprimento do corpo externo (mm)
    bico_diam: float = 12.5           # Diâmetro externo do bico de saída (mm)
    bico_comprimento: float = 28.0    # Comprimento vertical do bico (mm)
    castelo_diam: float = 16.0        # Diâmetro do castelo da válvula (mm)
    castelo_altura: float = 18.0      # Altura do castelo da válvula (mm)
    alavanca_comprimento: float = 42.0
    alavanca_largura: float = 10.0
    alavanca_espessura: float = 6.0


@dataclass(frozen=True)
class ExplodeParams:
    tampa_apoio_dz: float = 100.0
    balde_sup_dz: float = 210.0
    velas_dz: float = 590.0
    tampa_sup_dz: float = 490.0
    boia_dz: float = 55.0
    torneira_dx: float = 65.0


# Instâncias padrão
BALDE = BucketParams()
TAMPA = LidParams()
VELA = CandleParams()
BOIA = FloatValveParams()
GALAO = JugStandParams()
TORNEIRA = TapParams()
EXPLODE = ExplodeParams()

NUM_VELAS = VELA.num_velas

# Cores RGBA (0.0 a 1.0) para diferenciação de materiais no CAD / GLB
CORES = {
    "balde_plastico": (0.94, 0.96, 0.98, 0.88),     # PP5 / HDPE2 branco fosco levemente translúcido
    "tampa_plastico": (0.86, 0.90, 0.94, 1.00),     # Tampa branco-gelo opaco
    "vela_ceramica": (0.98, 0.97, 0.93, 1.00),      # Cerâmica microporosa off-white
    "vela_base_elast": (0.24, 0.27, 0.31, 1.00),    # Base plástica / arruela cinza escuro
    "vela_haste": (0.82, 0.85, 0.88, 1.00),         # Haste roscada plástica clara
    "boia_corpo": (0.92, 0.94, 0.96, 1.00),         # Corpo/braço da boia PP branco
    "boia_flutuador": (0.04, 0.62, 0.92, 1.00),     # Flutuador azul ciano
    "suporte_galao": (0.88, 0.91, 0.95, 1.00),      # Suporte de mesa branco-gelo
    "pino_fura_galao": (0.35, 0.40, 0.48, 1.00),    # Pino fura-galão cinza
    "galao_pet": (0.22, 0.68, 0.96, 0.45),          # Garrafão 20L azul translúcido
    "torneira_corpo": (0.18, 0.22, 0.28, 1.00),     # Corpo da torneira grafite
    "torneira_alavanca": (0.04, 0.52, 0.85, 1.00),  # Alavanca superior azul
    "silicone": (0.28, 0.32, 0.38, 1.00),           # Arruelas de vedação cinza escuro
}


def posicoes_velas_x(num_velas: int = NUM_VELAS) -> list[float]:
    """Retorna as coordenadas X (mm) das velas simetricamente ao eixo central."""
    if num_velas <= 1:
        return [0.0]
    meio = VELA.espacamento / 2.0
    return [-meio, meio]


def raio_externo_balde(z: float, p: BucketParams = BALDE) -> float:
    """Retorna o raio externo do balde cônico em uma altura z (0 <= z <= altura)."""
    t = max(0.0, min(1.0, z / p.altura))
    return (p.diam_base / 2.0) + t * ((p.diam_topo - p.diam_base) / 2.0)
