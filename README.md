# 💧 Sistema de Filtragem por Gravidade (Declorador DIY)

Projeto aberto com **modelagem CAD paramétrica em `build123d`**, **gabaritos de furação 1:1 para impressão A4**, **visualizador 3D online** e **pipeline automatizado via GitHub Actions** para um purificador de água por gravidade com dois baldes alimentícios empilháveis.

---

## 🌐 Visualizador 3D Interativo (`<model-viewer>`)

Inspecione o modelo em 3D (órbita, zoom, auto-rotação e alternância entre **Montado**, **Vista Explodida** e **Com Galão 20L**):

- **Online (GitHub Pages):** `https://andrelzinnn.github.io/filtro-gravidade-declorador/viewer/`
- **Preview da Interface:**
  ![Preview do Visualizador 3D](docs/renders/viewer_preview.png)

> [!TIP]
> Para ativar o link online no seu repositório: acesse **Settings → Pages → Source: GitHub Actions** (o workflow `.github/workflows/cad-pages.yml` faz o build do CAD e publica automaticamente a cada push na `main`).

---

## 📐 Vistas Técnicas CAD (`build123d`)

| Vista Isométrica | Corte Transversal (Seção XZ) | Vista Explodida (Eixo Z) |
| :---: | :---: | :---: |
| ![Vista Isométrica](docs/renders/vista_isometrica.png) | ![Corte Transversal](docs/renders/corte_transversal.png) | ![Vista Explodida](docs/renders/vista_explodida.png) |

---

## 🖨️ Gabaritos de Furação 1:1 (Folha A4)

Arquivos vetoriais gerados diretamente a partir das medidas de `cad/config.py` em **escala real 1:1 (`mm`)**, com barra de aferição de `50 mm` para validar a escala da impressora:

* **PDF pronto para impressão A4 (2 páginas):** [docs/gabaritos/gabarito_furacao_A4.pdf](docs/gabaritos/gabarito_furacao_A4.pdf)
  * **Página 1:** Fundo do balde superior (`Ø260 mm`, 2 centros a `95 mm`, furos `Ø13 mm`).
  * **Página 2:** Tampa de apoio intermediária (`Ø300 mm`, furos `Ø20 mm`) + gabarito recortável de altura da torneira (`Ø17 mm` a `38 mm` da base).
* **Vetores editáveis (SVG):**
  * [docs/gabaritos/gabarito_balde_superior.svg](docs/gabaritos/gabarito_balde_superior.svg)
  * [docs/gabaritos/gabarito_tampa_apoio.svg](docs/gabaritos/gabarito_tampa_apoio.svg)

---

## 🗂️ Estrutura do Repositório

```text
.
├── .github/workflows/
│   └── cad-pages.yml            # CI/CD: build CAD + renders + gabaritos + GitHub Pages
├── cad/
│   ├── config.py                # Parâmetros e dimensões centrais em mm (Unit.MM)
│   ├── filtro.py                # Modelagem B-Rep (baldes, velas, boia, torneira e galão 20L)
│   ├── render.py                # Renderização headless das vistas técnicas PNG
│   └── gabarito.py              # Geração dos gabaritos 1:1 em PDF A4 e SVG
├── viewer/
│   └── index.html               # Visualizador 3D com Google <model-viewer> (3 modos)
├── dist/
│   ├── filtro_montado.step      # CAD B-Rep padrão indústria (STEP)
│   ├── filtro_montado.stl       # Malha para prototipagem / impressão 3D
│   ├── filtro_montado.glb       # Montagem fechada com boia (glTF binário)
│   ├── filtro_explodido.glb     # Vista explodida no eixo Z (glTF binário)
│   └── filtro_com_galao.glb     # Torre completa com suporte fura-galão + garrafão 20L
├── docs/
│   ├── renders/                 # Vistas técnicas PNG e preview do visualizador
│   └── gabaritos/               # Gabaritos de furação 1:1 (PDF A4 e SVG)
├── requirements.txt
└── README.md
```

---

## ⚙️ Como Reproduzir Localmente

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python cad/filtro.py     # Gera STEP, STL e GLBs em dist/
python cad/render.py     # Gera vistas técnicas PNG em docs/renders/
python cad/gabarito.py   # Gera gabarito A4 1:1 (PDF/SVG) em docs/gabaritos/
```

---

## 📏 Especificações Paramétricas (`cad/config.py`)

| Componente | Dimensões Principais | Detalhes Construtivos |
| :--- | :--- | :--- |
| **Baldes Alimentícios (2×)** | Base `Ø260 mm`, Topo `Ø295 mm`, Altura `310 mm` | Parede `2,2 mm`, borda superior reforçada, `PP 5` ou `HDPE 2` virgem (BPA-free). |
| **Tampa de Apoio (Intermediária)** | `Ø300 mm` × `3,0 mm` | Aba lateral de encaixe (`16 mm`) + furos passantes de `Ø20 mm` alinhados às velas. |
| **Tampa Superior** | `Ø300 mm` × `3,0 mm` | Vedação superior (ou com furo central para o suporte fura-galão 20L). |
| **Velas Tripla Ação (`NUM_VELAS = 2`)** | Cerâmica `Ø58 mm` × `115 mm` | Base plástica + dupla arruela de silicone + haste roscada `Ø12 mm` × `35 mm` (`95 mm` entre centros). |
| **Boia Mecânica de Nível** | Flutuador `Ø36 × 38 mm`, braço `42 mm` | Acoplada à ponta da haste da vela para bloqueio automático contra transbordamento. |
| **Suporte + Garrafão 20L *(Opcional)*** | Suporte `Ø210/175 × 58 mm` + Galão `Ø270 mm` | Pino fura-galão central; exige tampa superior e intermediária rígidas (~40 kg de carga). |
| **Torneira Plástica** | Furo `Ø17 mm` a `38 mm` da base | Flange externo, dupla arruela de silicone, porca sextavada interna, corpo grafite e alavanca azul. |

---

## ⚠️ Protocolo de Operação e Manutenção

| Rotina | Frequência | Procedimento |
| :--- | :--- | :--- |
| **Comissionamento** | Primeiro uso | Lave baldes/tampas com detergente neutro (lado macio da esponja) e **descarte os primeiros 4 a 5 litros filtrados**. |
| **Local de Instalação** | Contínuo | Manter em local fresco e **longe da luz solar direta** (a água declorada perde o cloro residual). |
| **Limpeza da Vela** | Quando a vazão cair | Lave **apenas em água corrente**. **Nunca** utilize sabão, detergente, sal, açúcar ou hipoclorito na vela. |
| **Higienização dos Baldes** | Trimestral (3 meses) | **Remova as velas antes.** Higienize baldes e torneira com solução de hipoclorito (1 colher de sopa de água sanitária pura sem fragrância para cada 2 L de água por 15 min) e enxágue bem. |
| **Troca das Velas** | **6 meses** ou **500 L** | Substitua a(s) vela(s) no limite atingido primeiro devido à saturação do carvão ativado. |
