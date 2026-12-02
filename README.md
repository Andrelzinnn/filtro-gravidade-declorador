# 💧 Sistema de Filtragem por Gravidade (Declorador DIY)

Projeto aberto com **modelagem CAD paramétrica em `build123d`** de um purificador de água por gravidade com dois baldes alimentícios empilháveis, projetado para remoção de **excesso de cloro livre** e melhoria organoléptica (sabor e odor) sem energia elétrica ou pressão hidráulica.

---

## 📐 Vistas Técnicas CAD (`build123d`)

| Vista Isométrica | Corte Transversal (Seção XZ) | Vista Explodida (Eixo Z) |
| :---: | :---: | :---: |
| ![Vista Isométrica](docs/renders/vista_isometrica.png) | ![Corte Transversal](docs/renders/corte_transversal.png) | ![Vista Explodida](docs/renders/vista_explodida.png) |

### 🔍 Visualizador Interativo 3D (`<model-viewer>`)
Inspecione os arquivos `.glb` diretamente no navegador (órbita, zoom, auto-rotação e alternância entre **Montado** e **Vista Explodida**):
- Abra [viewer/index.html](viewer/index.html) servindo o repositório via HTTP local:
  ```bash
  python3 -m http.server 8000
  # Acesse: http://localhost:8000/viewer/
  ```

---

## 🗂️ Estrutura do Repositório

```text
.
├── cad/
│   ├── config.py              # Parâmetros e dimensões centrais em mm (Unit.MM)
│   ├── filtro.py              # Modelagem B-Rep paramétrica (build123d) e exportação
│   └── render.py              # Renderização headless das vistas técnicas PNG
├── viewer/
│   └── index.html             # Visualizador 3D com Google <model-viewer>
├── dist/
│   ├── filtro_montado.step    # CAD B-Rep padrão indústria (STEP)
│   ├── filtro_montado.stl     # Malha para prototipagem / impressão 3D
│   ├── filtro_montado.glb     # Montagem fechada com materiais (glTF binário)
│   └── filtro_explodido.glb   # Vista explodida no eixo Z (glTF binário)
├── docs/renders/
│   ├── vista_isometrica.png
│   ├── corte_transversal.png
│   └── vista_explodida.png
└── README.md
```

---

## ⚙️ Como Reproduzir a Modelagem CAD

```bash
# 1. Criar e ativar o ambiente virtual isolado
python3 -m venv .venv
source .venv/bin/activate

# 2. Instalar dependências CAD e renderização headless
pip install build123d trimesh pillow matplotlib numpy

# 3. Gerar STEP, STL e GLB (montado e explodido) em dist/
python cad/filtro.py

# 4. Gerar vistas técnicas PNG em docs/renders/
python cad/render.py
```

---

## 📏 Especificações Paramétricas (`cad/config.py`)

| Componente | Dimensões Principais | Detalhes Construtivos |
| :--- | :--- | :--- |
| **Baldes Alimentícios (2×)** | Base `Ø260 mm`, Topo `Ø295 mm`, Altura `310 mm` | Parede `2,2 mm`, borda superior reforçada, `PP 5` ou `HDPE 2` virgem (BPA-free). |
| **Tampa de Apoio (Intermediária)** | `Ø300 mm` × `3,0 mm` | Aba lateral de encaixe (`16 mm`) + furos passantes de `Ø20 mm` alinhados às velas. |
| **Tampa Superior** | `Ø300 mm` × `3,0 mm` | Vedação superior contra poeira e incidência de luz solar direta. |
| **Velas Tripla Ação (`NUM_VELAS = 2`)** | Cerâmica `Ø58 mm` × `115 mm` | Base plástica + arruelas de silicone + haste roscada `Ø12 mm` × `35 mm` passando pelos furos de `Ø13 mm` (fundo superior) e `Ø20 mm` (tampa de apoio). |
| **Torneira Plástica** | Furo `Ø17 mm` a `38 mm` da base | Flange externo, dupla arruela de silicone, porca sextavada interna, corpo grafite e alavanca superior azul. |

---

## ⚠️ Protocolo de Operação e Manutenção

| Rotina | Frequência | Procedimento |
| :--- | :--- | :--- |
| **Comissionamento** | Primeiro uso | Lave baldes/tampas com detergente neutro (lado macio da esponja) e **descarte os primeiros 4 a 5 litros filtrados**. |
| **Local de Instalação** | Contínuo | Manter em local fresco e **longe da luz solar direta** (a água declorada perde o cloro residual). |
| **Limpeza da Vela** | Quando a vazão cair | Lave **apenas em água corrente**. **Nunca** utilize sabão, detergente, sal, açúcar ou hipoclorito na vela. |
| **Higienização dos Baldes** | Trimestral (3 meses) | **Remova as velas antes.** Higienize baldes e torneira com solução de hipoclorito (1 colher de sopa de água sanitária pura sem fragrância para cada 2 L de água por 15 min) e enxágue bem. |
| **Troca das Velas** | **6 meses** ou **500 L** | Substitua a(s) vela(s) no limite atingido primeiro devido à saturação do carvão ativado. |
