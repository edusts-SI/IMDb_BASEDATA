"""
gerador_graficos.py v2.0 — IMDb Database Benchmark Visualizer
=============================================================
Gera 8 graficos abrangentes no estilo Dark Tech comparando:
  - Tempo de ordenacao por algoritmo e estrutura (linhas)
  - Numero de comparacoes por algoritmo e estrutura (linhas)
  - Numero de movimentacoes por algoritmo e estrutura (linhas)
  - Painel completo: 3 estruturas x 3 metricas (grade 3x3)
  - Busca: tempo e comparacoes (4 metodos)
  - Arvores: BST vs AVL (inserção, altura, comparacoes)
  - Dashboard geral resumido

Dependencias:
    pip install matplotlib pandas numpy

Uso:
    python -X utf8 gerador_graficos.py
"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr  = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

for _pkg in ['matplotlib', 'pandas', 'numpy']:
    try: __import__(_pkg)
    except ImportError:
        print(f'[ERRO] Instale as dependencias: pip install matplotlib pandas numpy')
        sys.exit(1)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import numpy as np
import pandas as pd

# ============================================================================
# TEMA DARK TECH
# ============================================================================
BG        = '#0d1117'
GRID_C    = '#1a2332'
BORDER    = '#30405a'
FG        = '#e6edf3'
FG_DIM    = '#8b949e'
ACCENT    = '#a8ff3e'   # verde lima — melhor resultado
DANGER    = '#ff6b6b'   # coral — pior resultado

# Cores por ESTRUTURA DE DADOS (para linhas nos graficos comparativos)
C_ESTRUTURA = {
    'ListaArranjo':   '#38bdf8',   # azul ceu
    'ListaEncadeada': '#a78bfa',   # violeta
    'ListaDupla':     '#34d399',   # esmeralda
}
NOME_CURTO = {
    'ListaArranjo':   'Lista Arranjo',
    'ListaEncadeada': 'Lista Encadeada',
    'ListaDupla':     'Lista Dupla Enc.',
}

# Cores por ALGORITMO (para barras nos paineis individuais)
C_ALGO = {
    'BubbleSort':    '#f97316',   # laranja
    'SelectionSort': '#38bdf8',   # azul
    'InsertionSort': '#fb7185',   # rosa
    'HeapSort':      '#ff6b6b',   # coral
    'QuickSort':     '#34d399',   # esmeralda
    'MergeSort':     '#a78bfa',   # violeta
}

# Cores para BUSCA
C_BUSCA = {
    'Sequencial': '#00f5ff',   # cyan
    'Binaria':    '#ff00ff',   # magenta
    'BST':        '#a8ff3e',   # verde lima
    'AVL':        '#ffb700',   # ambar
}

# Ordem dos algoritmos: do pior para o melhor (em geral)
ORDEM_ALGO = ['BubbleSort', 'SelectionSort', 'InsertionSort', 'HeapSort', 'QuickSort', 'MergeSort']
ESTRUTURAS  = ['ListaArranjo', 'ListaEncadeada', 'ListaDupla']

# ============================================================================
# CONFIGURACAO DO TEMA
# ============================================================================
def setup_tema():
    plt.rcParams.update({
        'figure.facecolor': BG,
        'axes.facecolor':   BG,
        'axes.edgecolor':   BORDER,
        'axes.labelcolor':  FG,
        'axes.titlecolor':  FG,
        'axes.titlesize':   13,
        'axes.labelsize':   11,
        'axes.titlepad':    14,
        'axes.grid':        True,
        'axes.spines.top':  False,
        'axes.spines.right':False,
        'grid.color':       GRID_C,
        'grid.linewidth':   0.75,
        'grid.alpha':       0.9,
        'xtick.color':      FG_DIM,
        'ytick.color':      FG_DIM,
        'xtick.labelsize':  9.5,
        'ytick.labelsize':  9.5,
        'legend.facecolor': '#0f1621',
        'legend.edgecolor': BORDER,
        'legend.labelcolor':FG,
        'legend.fontsize':  9.5,
        'savefig.dpi':      300,
        'savefig.facecolor':BG,
        'savefig.bbox':     'tight',
        'font.family':      'DejaVu Sans',
    })

def estilizar(ax):
    ax.set_facecolor(BG)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(BORDER)
    ax.spines['bottom'].set_color(BORDER)
    ax.tick_params(colors=FG_DIM)

def salvar(fig, nome):
    fig.savefig(nome, dpi=300, bbox_inches='tight', facecolor=BG)
    print(f'  [OK] {nome}')
    plt.close(fig)

# ============================================================================
# PRIMITIVAS DE PLOTAGEM
# ============================================================================
def glow_line(ax, x, y, cor, lw=2.5, marker='o', label=None, ms=8):
    """Linha com efeito glow (camadas de alfa decrescente)."""
    for a_, lw_ in [(0.06, 15), (0.13, 9), (0.26, 5)]:
        ax.plot(x, y, color=cor, linewidth=lw_, alpha=a_, zorder=2)
    return ax.plot(x, y, color=cor, linewidth=lw, marker=marker,
                   markersize=ms, markeredgecolor=BG, markeredgewidth=1.8,
                   zorder=3, label=label)[0]

def marcar_extremos(ax, x_vals, y_arr, cor):
    """Marca estrela no minimo e X no maximo da serie."""
    y = list(y_arr)
    if not y or max(y) == 0: return
    idx_min = y.index(min(y))
    idx_max = y.index(max(y))
    ax.plot(idx_min, y[idx_min], marker='*', color=ACCENT,
            markersize=18, zorder=5, markeredgecolor=BG, markeredgewidth=1.2)
    ax.plot(idx_max, y[idx_max], marker='X', color=DANGER,
            markersize=12, zorder=5, markeredgecolor=BG, markeredgewidth=1.2)

def barra_com_label(ax, x, altura, cor, largura=0.25, label_fmt='{:.0f}', fontsize=8):
    """Desenha barra com rotulo no topo."""
    bar = ax.bar(x, altura, width=largura, color=cor,
                 edgecolor=BG, linewidth=1.5, zorder=3)
    if altura > 0:
        ax.text(x, altura * 1.02, label_fmt.format(altura),
                ha='center', va='bottom', fontsize=fontsize,
                color=FG, fontweight='bold')
    return bar

def badge_n(ax, n, pos=(0.01, 0.97)):
    """Exibe badge com o tamanho N do dataset."""
    ax.text(pos[0], pos[1], f'N = {int(n):,} registros',
            transform=ax.transAxes, color=FG_DIM, fontsize=8.5,
            va='top', ha='left',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#141d2b',
                      edgecolor=BORDER, alpha=0.8))

def legenda_extremos(ax, loc='upper right'):
    """Adiciona legenda explicando os simbolos de minimo e maximo."""
    patches = [
        plt.Line2D([0], [0], marker='*', color=ACCENT, markersize=12,
                   markeredgecolor=BG, linewidth=0, label='Melhor (MIN)'),
        plt.Line2D([0], [0], marker='X', color=DANGER, markersize=9,
                   markeredgecolor=BG, linewidth=0, label='Pior (MAX)'),
    ]
    return patches

# ============================================================================
# LEITURA E PREPARACAO DOS DADOS
# ============================================================================
CSV = 'resultados_benchmark.csv'

def carregar():
    if not os.path.exists(CSV):
        print(f'\n[ERRO] "{CSV}" nao encontrado.')
        print('  Execute no Java: opcao 1 -> 6 (Executar TODOS) e depois 1 -> 9 (Comparativo Buscas).')
        sys.exit(1)
    df = pd.read_csv(CSV)
    df.columns = df.columns.str.strip()
    for c in ['tamanhoN', 'tempoMs', 'comparacoes']:
        df[c] = pd.to_numeric(df[c], errors='coerce').fillna(0)
    # movimentacoes: coluna opcional (adicionada na v2)
    if 'movimentacoes' in df.columns:
        df['movimentacoes'] = pd.to_numeric(df['movimentacoes'], errors='coerce').fillna(0)
    else:
        df['movimentacoes'] = 0
    print(f'  {len(df)} registros carregados de "{CSV}"')
    return df

def prep_ordenacao(df):
    """Extrai e prepara dataframe de ordenacao."""
    d = df[df['operacao'] == 'Ordenacao'].copy()
    if d.empty: return d
    d['algoritmo']   = d['estrutura'].str.split('_').str[-1]
    d['estrut_base'] = d['estrutura'].str.split('_').str[0]
    return d

def pivot(df_ord, metrica):
    """Pivot algoritmo × estrutura para uma metrica."""
    if df_ord.empty: return pd.DataFrame()
    p = df_ord.pivot_table(index='algoritmo', columns='estrut_base',
                           values=metrica, aggfunc='mean')
    order = [a for a in ORDEM_ALGO if a in p.index]
    return p.reindex(order)

# ============================================================================
# GRAFICO 01 — Linha: Tempo de Ordenacao por Algoritmo (3 estruturas)
# ============================================================================
def g01_linha_tempo(df):
    df_ord = prep_ordenacao(df)
    if df_ord.empty: print('  [AVISO] Sem dados de Ordenacao (G01).'); return
    p = pivot(df_ord, 'tempoMs')
    x = np.arange(len(p))

    fig, ax = plt.subplots(figsize=(13, 7))
    fig.patch.set_facecolor(BG)

    patches_leg = []
    for est in ESTRUTURAS:
        if est not in p.columns: continue
        y = p[est].values
        glow_line(ax, x, y, C_ESTRUTURA[est], label=NOME_CURTO[est])
        marcar_extremos(ax, x, y, C_ESTRUTURA[est])
        patches_leg.append(mpatches.Patch(color=C_ESTRUTURA[est], label=NOME_CURTO[est]))

    ax.set_xticks(x)
    ax.set_xticklabels(list(p.index), fontsize=10.5, rotation=15, ha='right')
    ax.set_ylabel('Tempo de Execucao (ms)', color=FG_DIM, fontsize=11)
    ax.set_xlabel('Algoritmo de Ordenacao  (ordenados do pior ao melhor caso geral)', color=FG_DIM, fontsize=10)
    estilizar(ax)

    ax.set_title('Tempo de Ordenacao por Algoritmo e Estrutura de Dados',
                 color=FG, fontsize=15, fontweight='bold', pad=18)
    ax.text(0.5, 1.01, 'Quanto menor a curva, mais rapido o algoritmo naquela estrutura   '
            '[* = minimo  |  X = maximo]',
            transform=ax.transAxes, ha='center', color=FG_DIM, fontsize=9)

    patches_leg += legenda_extremos(ax)
    ax.legend(handles=patches_leg, loc='upper right')

    n = int(df_ord['tamanhoN'].iloc[0]) if len(df_ord) else 0
    badge_n(ax, n)
    salvar(fig, 'grafico_01_tempo_ordenacao.png')

# ============================================================================
# GRAFICO 02 — Linha: Comparacoes de Ordenacao por Algoritmo
# ============================================================================
def g02_linha_comparacoes(df):
    df_ord = prep_ordenacao(df)
    if df_ord.empty: print('  [AVISO] Sem dados de Ordenacao (G02).'); return
    p = pivot(df_ord, 'comparacoes')
    x = np.arange(len(p))

    fig, ax = plt.subplots(figsize=(13, 7))
    fig.patch.set_facecolor(BG)

    patches_leg = []
    for est in ESTRUTURAS:
        if est not in p.columns: continue
        y = p[est].values
        glow_line(ax, x, y, C_ESTRUTURA[est], label=NOME_CURTO[est])
        marcar_extremos(ax, x, y, C_ESTRUTURA[est])
        patches_leg.append(mpatches.Patch(color=C_ESTRUTURA[est], label=NOME_CURTO[est]))

    ax.set_xticks(x)
    ax.set_xticklabels(list(p.index), fontsize=10.5, rotation=15, ha='right')
    ax.set_ylabel('Numero de Comparacoes', color=FG_DIM, fontsize=11)
    ax.set_xlabel('Algoritmo de Ordenacao', color=FG_DIM, fontsize=10)
    estilizar(ax)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:,.0f}'))

    ax.set_title('Numero de Comparacoes por Algoritmo e Estrutura de Dados',
                 color=FG, fontsize=15, fontweight='bold', pad=18)
    ax.text(0.5, 1.01, 'Quanto menos comparacoes, mais eficiente o algoritmo   '
            '[* = minimo  |  X = maximo]',
            transform=ax.transAxes, ha='center', color=FG_DIM, fontsize=9)

    patches_leg += legenda_extremos(ax)
    ax.legend(handles=patches_leg, loc='upper right')

    n = int(df_ord['tamanhoN'].iloc[0]) if len(df_ord) else 0
    badge_n(ax, n)
    salvar(fig, 'grafico_02_comparacoes_ordenacao.png')

# ============================================================================
# GRAFICO 03 — Linha: Movimentacoes de Ordenacao por Algoritmo
# ============================================================================
def g03_linha_movimentacoes(df):
    df_ord = prep_ordenacao(df)
    if df_ord.empty: print('  [AVISO] Sem dados de Ordenacao (G03).'); return
    p = pivot(df_ord, 'movimentacoes')
    if p.empty or p.values.sum() == 0:
        print('  [AVISO] Sem dados de Movimentacoes no CSV. Recompile e rode novamente (G03).')
        return
    x = np.arange(len(p))

    fig, ax = plt.subplots(figsize=(13, 7))
    fig.patch.set_facecolor(BG)

    patches_leg = []
    for est in ESTRUTURAS:
        if est not in p.columns: continue
        y = p[est].values
        glow_line(ax, x, y, C_ESTRUTURA[est], label=NOME_CURTO[est])
        marcar_extremos(ax, x, y, C_ESTRUTURA[est])
        patches_leg.append(mpatches.Patch(color=C_ESTRUTURA[est], label=NOME_CURTO[est]))

    ax.set_xticks(x)
    ax.set_xticklabels(list(p.index), fontsize=10.5, rotation=15, ha='right')
    ax.set_ylabel('Numero de Movimentacoes (trocas)', color=FG_DIM, fontsize=11)
    ax.set_xlabel('Algoritmo de Ordenacao', color=FG_DIM, fontsize=10)
    estilizar(ax)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:,.0f}'))

    ax.set_title('Numero de Movimentacoes por Algoritmo e Estrutura de Dados',
                 color=FG, fontsize=15, fontweight='bold', pad=18)
    ax.text(0.5, 1.01, 'Menos movimentacoes = menos custo de escrita/acesso a memoria   '
            '[* = minimo  |  X = maximo]',
            transform=ax.transAxes, ha='center', color=FG_DIM, fontsize=9)

    patches_leg += legenda_extremos(ax)
    ax.legend(handles=patches_leg, loc='upper right')

    n = int(df_ord['tamanhoN'].iloc[0]) if len(df_ord) else 0
    badge_n(ax, n)
    salvar(fig, 'grafico_03_movimentacoes_ordenacao.png')

# ============================================================================
# GRAFICO 04 — Grade 3x3: por estrutura, por metrica (barras por algoritmo)
# ============================================================================
def g04_grade_estruturas(df):
    df_ord = prep_ordenacao(df)
    if df_ord.empty: print('  [AVISO] Sem dados de Ordenacao (G04).'); return

    metricas = [
        ('tempoMs',       'Tempo (ms)',                 '{:.0f}ms'),
        ('comparacoes',   'Num. Comparacoes',           '{:,.0f}'),
        ('movimentacoes', 'Num. Movimentacoes (trocas)', '{:,.0f}'),
    ]
    estruturas_presentes = [e for e in ESTRUTURAS
                            if e in df_ord['estrut_base'].values]
    if not estruturas_presentes:
        print('  [AVISO] Nenhuma estrutura encontrada (G04).'); return

    n_rows = len(estruturas_presentes)
    n_cols = len(metricas)
    fig, axes = plt.subplots(n_rows, n_cols,
                             figsize=(6.5 * n_cols, 5.5 * n_rows))
    fig.patch.set_facecolor(BG)
    if n_rows == 1:
        axes = [axes]
    if n_cols == 1:
        axes = [[ax] for ax in axes]

    n = int(df_ord['tamanhoN'].iloc[0]) if len(df_ord) else 0

    for row, est in enumerate(estruturas_presentes):
        sub_e = df_ord[df_ord['estrut_base'] == est]
        for col, (metrica, ylabel, fmt) in enumerate(metricas):
            ax = axes[row][col]
            estilizar(ax)

            alg_vals, alg_labels, alg_cores = [], [], []
            for alg in ORDEM_ALGO:
                sub_a = sub_e[sub_e['algoritmo'] == alg]
                if sub_a.empty: continue
                val = float(sub_a[metrica].mean())
                alg_vals.append(val)
                alg_labels.append(alg)
                alg_cores.append(C_ALGO.get(alg, '#ffffff'))

            if not alg_vals:
                ax.set_visible(False); continue

            x_pos = np.arange(len(alg_labels))
            bars = ax.bar(x_pos, alg_vals, color=alg_cores,
                          width=0.62, edgecolor=BG, linewidth=1.5, zorder=3)

            # Destaque: menor valor (melhor)
            min_idx = alg_vals.index(min(alg_vals))
            max_idx = alg_vals.index(max(alg_vals))
            ax.bar(min_idx, alg_vals[min_idx], color=alg_cores[min_idx],
                   width=0.62, edgecolor=ACCENT, linewidth=2.5, zorder=4)
            ax.bar(max_idx, alg_vals[max_idx], color=alg_cores[max_idx],
                   width=0.62, edgecolor=DANGER, linewidth=2.5, zorder=4)

            # Labels nas barras
            max_v = max(alg_vals) or 1
            for i, (bar, val) in enumerate(zip(bars, alg_vals)):
                lbl = fmt.format(val)
                ax.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + max_v * 0.012,
                        lbl, ha='center', va='bottom',
                        fontsize=7.5, color=FG, fontweight='bold')

            ax.set_xticks(x_pos)
            ax.set_xticklabels(alg_labels, rotation=30, ha='right', fontsize=8.5)
            ax.yaxis.set_major_formatter(plt.FuncFormatter(
                lambda v, _: f'{v:,.0f}' if v >= 100 else f'{v:.1f}'))

            # Titulo da celula
            if row == 0:
                ax.set_title(ylabel, color=FG, fontsize=12, fontweight='bold', pad=10)
            if col == 0:
                ax.set_ylabel(NOME_CURTO[est], color=C_ESTRUTURA[est],
                              fontsize=12, fontweight='bold', labelpad=8)

    # Titulo geral e subtitulo
    fig.suptitle('Comparativo Completo: Estruturas de Dados x Algoritmos x Metricas',
                 color=FG, fontsize=16, fontweight='bold', y=1.01)
    fig.text(0.5, 0.998,
             f'N = {n:,} registros  |  Borda verde = melhor  |  Borda vermelha = pior  |  '
             f'Colunas: Tempo | Comparacoes | Movimentacoes',
             ha='center', color=FG_DIM, fontsize=9)

    # Legenda de algoritmos
    leg_patches = [mpatches.Patch(color=C_ALGO[a], label=a)
                   for a in ORDEM_ALGO if a in (df_ord['algoritmo'].unique())]
    fig.legend(handles=leg_patches, loc='lower center', ncol=len(leg_patches),
               bbox_to_anchor=(0.5, -0.03), framealpha=0.9, fontsize=9.5)

    plt.tight_layout()
    salvar(fig, 'grafico_04_grade_estruturas.png')

# ============================================================================
# GRAFICO 05 — Linhas por Estrutura: 3 metricas sobrepostas (escala dupla)
# ============================================================================
def g05_por_estrutura_linhas(df):
    """Para cada estrutura: 3 linhas (tempo, comparacoes, movimentacoes) x algoritmos."""
    df_ord = prep_ordenacao(df)
    if df_ord.empty: print('  [AVISO] Sem dados de Ordenacao (G05).'); return

    estruturas_presentes = [e for e in ESTRUTURAS
                            if e in df_ord['estrut_base'].values]
    if not estruturas_presentes: return

    fig, axes = plt.subplots(1, len(estruturas_presentes),
                             figsize=(8 * len(estruturas_presentes), 7.5))
    fig.patch.set_facecolor(BG)
    if len(estruturas_presentes) == 1:
        axes = [axes]

    n = int(df_ord['tamanhoN'].iloc[0]) if len(df_ord) else 0
    metricas_info = [
        ('tempoMs',       '#38bdf8', 'Tempo (ms)'),
        ('comparacoes',   '#a78bfa', 'Comparacoes'),
        ('movimentacoes', '#34d399', 'Movimentacoes'),
    ]

    for idx, est in enumerate(estruturas_presentes):
        ax = axes[idx]
        ax2 = ax.twinx()   # eixo secundario para metricas de escala diferente
        estilizar(ax)
        ax2.set_facecolor(BG)
        ax2.spines['top'].set_visible(False)
        ax2.spines['left'].set_visible(False)
        ax2.spines['right'].set_color(BORDER)
        ax2.spines['bottom'].set_color(BORDER)
        ax2.tick_params(colors=FG_DIM)

        sub_e = df_ord[df_ord['estrut_base'] == est]
        x_labels = [a for a in ORDEM_ALGO if a in sub_e['algoritmo'].values]
        x = np.arange(len(x_labels))

        leg_handles = []
        for metrica, cor, nome in metricas_info:
            y_vals = []
            for alg in x_labels:
                sub_a = sub_e[sub_e['algoritmo'] == alg]
                if sub_a.empty:
                    y_vals.append(0)
                else:
                    y_vals.append(float(sub_a[metrica].mean()))

            if max(y_vals) == 0: continue
            # Tempo usa eixo primario; comp/mov usam secundario (escala maior)
            target_ax = ax if metrica == 'tempoMs' else ax2
            line = glow_line(target_ax, x, y_vals, cor, lw=2.3, ms=8, label=nome)
            leg_handles.append(line)

        ax.set_xticks(x)
        ax.set_xticklabels(x_labels, rotation=30, ha='right', fontsize=9.5)
        ax.set_ylabel('Tempo (ms)', color='#38bdf8', fontsize=10)
        ax2.set_ylabel('Comparacoes / Movimentacoes', color='#a78bfa', fontsize=10)
        ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:,.0f}'))

        cor_titulo = C_ESTRUTURA.get(est, FG)
        ax.set_title(f'{NOME_CURTO.get(est, est)}\n'
                     f'Tempo (azul)  Comparacoes (violeta)  Movimentacoes (verde)',
                     color=cor_titulo, fontsize=11, fontweight='bold', pad=12)
        ax.legend(handles=leg_handles, loc='upper right', fontsize=8.5)
        badge_n(ax, n)

    fig.suptitle('Desempenho por Estrutura: Todas as Metricas de Ordenacao',
                 color=FG, fontsize=15, fontweight='bold', y=1.02)
    plt.tight_layout()
    salvar(fig, 'grafico_05_por_estrutura_linhas.png')

# ============================================================================
# GRAFICO 06 — Busca: Tempo (4 metodos em linha)
# ============================================================================
def g06_busca_tempo(df):
    buscas = df[df['operacao'] == 'Busca'].copy()
    if buscas.empty:
        print('  [AVISO] Sem dados de Busca (G06). Execute opcao 9 no benchmark.'); return

    fig, ax = plt.subplots(figsize=(11, 6.5))
    fig.patch.set_facecolor(BG)

    metodos = ['Sequencial', 'Binaria', 'BST', 'AVL']
    n_vals  = sorted(buscas['tamanhoN'].unique())
    x       = np.arange(len(metodos))
    y_dict  = {}

    for m in metodos:
        sub = buscas[buscas['estrutura'] == m]
        y_dict[m] = float(sub['tempoMs'].mean()) if not sub.empty else 0

    y_vals = [y_dict.get(m, 0) for m in metodos]
    max_v  = max(y_vals) or 1

    # Uma barra por metodo + linha de tendencia
    for i, (m, val) in enumerate(zip(metodos, y_vals)):
        cor = C_BUSCA.get(m, '#fff')
        barra_com_label(ax, i, val, cor, largura=0.5,
                        label_fmt='{:.4f}ms', fontsize=9)

    glow_line(ax, x, y_vals, '#ffffff', lw=1.8, ms=7, label='Tendencia')

    # Destaque min/max
    idx_min = y_vals.index(min(y_vals))
    idx_max = y_vals.index(max(y_vals))
    ax.plot(idx_min, y_vals[idx_min], marker='*', color=ACCENT,
            markersize=20, zorder=5, markeredgecolor=BG, markeredgewidth=1.2)
    ax.plot(idx_max, y_vals[idx_max], marker='X', color=DANGER,
            markersize=13, zorder=5, markeredgecolor=BG, markeredgewidth=1.2)

    ax.set_xticks(x)
    ax.set_xticklabels(metodos, fontsize=11)
    ax.set_ylabel('Tempo de Busca (ms)', color=FG_DIM, fontsize=11)
    ax.set_xlabel('Metodo de Busca', color=FG_DIM, fontsize=10)
    estilizar(ax)

    ax.set_title('Comparativo de Tempo de Busca — 4 Metodos',
                 color=FG, fontsize=15, fontweight='bold', pad=18)
    ax.text(0.5, 1.01,
            'Pior caso: ultimo elemento da base  |  [* = mais rapido  |  X = mais lento]',
            transform=ax.transAxes, ha='center', color=FG_DIM, fontsize=9)

    patches = [mpatches.Patch(color=C_BUSCA.get(m, '#fff'), label=m) for m in metodos]
    patches += legenda_extremos(ax)
    ax.legend(handles=patches, loc='upper left')

    n = int(buscas['tamanhoN'].iloc[0]) if len(buscas) else 0
    badge_n(ax, n)
    salvar(fig, 'grafico_06_busca_tempo.png')

# ============================================================================
# GRAFICO 07 — Busca: Comparacoes (4 metodos)
# ============================================================================
def g07_busca_comparacoes(df):
    buscas = df[df['operacao'] == 'Busca'].copy()
    if buscas.empty:
        print('  [AVISO] Sem dados de Busca (G07).'); return

    fig, ax = plt.subplots(figsize=(11, 6.5))
    fig.patch.set_facecolor(BG)

    metodos = ['Sequencial', 'Binaria', 'BST', 'AVL']
    x = np.arange(len(metodos))
    y_dict = {}

    for m in metodos:
        sub = buscas[buscas['estrutura'] == m]
        y_dict[m] = float(sub['comparacoes'].mean()) if not sub.empty else 0

    y_vals = [y_dict.get(m, 0) for m in metodos]

    for i, (m, val) in enumerate(zip(metodos, y_vals)):
        cor = C_BUSCA.get(m, '#fff')
        barra_com_label(ax, i, val, cor, largura=0.5,
                        label_fmt='{:,.0f}', fontsize=9)

    glow_line(ax, x, y_vals, '#ffffff', lw=1.8, ms=7)

    idx_min = y_vals.index(min(y_vals))
    idx_max = y_vals.index(max(y_vals))
    ax.plot(idx_min, y_vals[idx_min], marker='*', color=ACCENT,
            markersize=20, zorder=5, markeredgecolor=BG)
    ax.plot(idx_max, y_vals[idx_max], marker='X', color=DANGER,
            markersize=13, zorder=5, markeredgecolor=BG)

    ax.set_xticks(x)
    ax.set_xticklabels(metodos, fontsize=11)
    ax.set_ylabel('Numero de Comparacoes', color=FG_DIM, fontsize=11)
    ax.set_xlabel('Metodo de Busca', color=FG_DIM, fontsize=10)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:,.0f}'))
    estilizar(ax)

    ax.set_title('Comparativo de Comparacoes de Busca — 4 Metodos',
                 color=FG, fontsize=15, fontweight='bold', pad=18)
    ax.text(0.5, 1.01,
            'Menos comparacoes = algoritmo acessa menos elementos para encontrar o alvo',
            transform=ax.transAxes, ha='center', color=FG_DIM, fontsize=9)

    patches = [mpatches.Patch(color=C_BUSCA.get(m, '#fff'), label=m) for m in metodos]
    patches += legenda_extremos(ax)
    ax.legend(handles=patches, loc='upper left')

    n = int(buscas['tamanhoN'].iloc[0]) if len(buscas) else 0
    badge_n(ax, n)
    salvar(fig, 'grafico_07_busca_comparacoes.png')

# ============================================================================
# GRAFICO 08 — Arvores: BST vs AVL — 3 metricas lado a lado
# ============================================================================
def g08_arvores(df):
    ins  = df[df['operacao'] == 'Insercao'].copy()
    alt  = df[df['operacao'] == 'Altura'].copy()

    if ins.empty and alt.empty:
        print('  [AVISO] Sem dados de Arvores (G08).'); return

    fig, axes = plt.subplots(1, 3, figsize=(16, 7))
    fig.patch.set_facecolor(BG)

    arvores = ['BST', 'AVL']
    cores_a = {'BST': C_BUSCA['BST'], 'AVL': C_BUSCA['AVL']}
    x = np.arange(len(arvores))
    largura = 0.4

    # Painel 1 — Tempo de insercao
    ax = axes[0]
    estilizar(ax)
    vals = []
    for arv in arvores:
        sub = ins[ins['estrutura'] == arv]
        vals.append(float(sub['tempoMs'].mean()) if not sub.empty else 0)
    for i, (arv, val) in enumerate(zip(arvores, vals)):
        barra_com_label(ax, i, val, cores_a[arv], largura=largura,
                        label_fmt='{:.0f} ms', fontsize=10)
    if max(vals) > 0:
        ax.plot(vals.index(min(vals)), min(vals), marker='*',
                color=ACCENT, markersize=20, zorder=5, markeredgecolor=BG)
    ax.set_xticks(x); ax.set_xticklabels(arvores, fontsize=12)
    ax.set_ylabel('Tempo de Insercao de Todos os Elementos (ms)', color=FG_DIM)
    ax.set_title('Tempo de Insercao', color=FG, fontsize=12, fontweight='bold')

    # Painel 2 — Altura
    ax = axes[1]
    estilizar(ax)
    vals_h = []
    for arv in arvores:
        sub = alt[alt['estrutura'] == arv]
        vals_h.append(int(sub['tempoMs'].mean()) if not sub.empty else 0)
    for i, (arv, val) in enumerate(zip(arvores, vals_h)):
        barra_com_label(ax, i, val, cores_a[arv], largura=largura,
                        label_fmt='{:.0f} nos', fontsize=10)
    if max(vals_h) > 0:
        ax.plot(vals_h.index(min(vals_h)), min(vals_h), marker='*',
                color=ACCENT, markersize=20, zorder=5, markeredgecolor=BG)
    # Linha de referencia log2(n)
    n = int(alt['tamanhoN'].iloc[-1]) if len(alt) else 0
    if n > 0:
        log2n = np.log2(n)
        ax.axhline(log2n, color='#ffffff', lw=1.2, ls='--', alpha=0.35)
        ax.text(1.35, log2n + max(vals_h) * 0.01,
                f'log2(N) = {log2n:.1f}', color='#ffffff', alpha=0.4, fontsize=8.5)
    # Diferenca percentual
    if vals_h[0] > 0 and vals_h[1] > 0:
        diff = (vals_h[0] - vals_h[1]) / vals_h[0] * 100
        ax.text(0.5, 0.96, f'AVL {diff:.1f}% mais baixa que BST',
                transform=ax.transAxes, ha='center', va='top',
                color=ACCENT, fontsize=10, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.4', facecolor='#1a2a10',
                          edgecolor=ACCENT, alpha=0.85))
    ax.set_xticks(x); ax.set_xticklabels(arvores, fontsize=12)
    ax.set_ylabel('Altura da Arvore (nos)', color=FG_DIM)
    ax.set_title('Altura da Arvore', color=FG, fontsize=12, fontweight='bold')

    # Painel 3 — Comparacoes de insercao
    ax = axes[2]
    estilizar(ax)
    vals_c = []
    for arv in arvores:
        sub = ins[ins['estrutura'] == arv]
        vals_c.append(float(sub['comparacoes'].mean()) if not sub.empty else 0)
    for i, (arv, val) in enumerate(zip(arvores, vals_c)):
        barra_com_label(ax, i, val, cores_a[arv], largura=largura,
                        label_fmt='{:,.0f}', fontsize=9.5)
    if max(vals_c) > 0:
        ax.plot(vals_c.index(min(vals_c)), min(vals_c), marker='*',
                color=ACCENT, markersize=20, zorder=5, markeredgecolor=BG)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:,.0f}'))
    ax.set_xticks(x); ax.set_xticklabels(arvores, fontsize=12)
    ax.set_ylabel('Total de Comparacoes na Insercao', color=FG_DIM)
    ax.set_title('Comparacoes na Insercao', color=FG, fontsize=12, fontweight='bold')

    fig.suptitle('Arvores Binaria (BST) vs AVL — Comparativo de Eficiencia',
                 color=FG, fontsize=15, fontweight='bold', y=1.03)
    fig.text(0.5, 1.002,
             f'N = {n:,} elementos inseridos  |  * = melhor resultado',
             ha='center', color=FG_DIM, fontsize=9)

    patches = [mpatches.Patch(color=cores_a[a], label=a) for a in arvores]
    fig.legend(handles=patches, loc='lower center', ncol=2,
               bbox_to_anchor=(0.5, -0.04))

    plt.tight_layout()
    salvar(fig, 'grafico_08_arvores_bst_avl.png')

# ============================================================================
# GRAFICO 09 — Dashboard: resumo visual completo (3x3)
# ============================================================================
def g09_dashboard(df):
    df_ord = prep_ordenacao(df)
    buscas = df[df['operacao'] == 'Busca'].copy()
    ins    = df[df['operacao'] == 'Insercao'].copy()
    alt    = df[df['operacao'] == 'Altura'].copy()

    fig = plt.figure(figsize=(22, 16), facecolor=BG)
    fig.suptitle('Dashboard de Performance — IMDb Database Benchmark',
                 color=FG, fontsize=19, fontweight='bold', y=0.99)
    gs = gridspec.GridSpec(3, 3, figure=fig, hspace=0.52, wspace=0.38)

    # ── Painel [0,0] Linha: Tempo ordenacao ──────────────────────────────
    ax = fig.add_subplot(gs[0, 0])
    if not df_ord.empty:
        p = pivot(df_ord, 'tempoMs')
        x = np.arange(len(p))
        for est in ESTRUTURAS:
            if est not in p.columns: continue
            glow_line(ax, x, p[est].values, C_ESTRUTURA[est],
                      label=NOME_CURTO[est], lw=2, ms=6)
        ax.set_xticks(x); ax.set_xticklabels(list(p.index), rotation=25, ha='right', fontsize=8)
        ax.legend(fontsize=7, loc='upper right')
    ax.set_title('Tempo de Ordenacao (ms)', color=FG, fontsize=11, fontweight='bold')
    ax.set_ylabel('ms', color=FG_DIM, fontsize=9)
    estilizar(ax)

    # ── Painel [0,1] Linha: Comparacoes ordenacao ────────────────────────
    ax = fig.add_subplot(gs[0, 1])
    if not df_ord.empty:
        p = pivot(df_ord, 'comparacoes')
        x = np.arange(len(p))
        for est in ESTRUTURAS:
            if est not in p.columns: continue
            glow_line(ax, x, p[est].values, C_ESTRUTURA[est],
                      label=NOME_CURTO[est], lw=2, ms=6)
        ax.set_xticks(x); ax.set_xticklabels(list(p.index), rotation=25, ha='right', fontsize=8)
        ax.legend(fontsize=7, loc='upper right')
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v/1000:.0f}k'))
    ax.set_title('Comparacoes de Ordenacao', color=FG, fontsize=11, fontweight='bold')
    ax.set_ylabel('(mil)', color=FG_DIM, fontsize=9)
    estilizar(ax)

    # ── Painel [0,2] Linha: Movimentacoes ordenacao ──────────────────────
    ax = fig.add_subplot(gs[0, 2])
    if not df_ord.empty:
        p = pivot(df_ord, 'movimentacoes')
        if p.values.sum() > 0:
            x = np.arange(len(p))
            for est in ESTRUTURAS:
                if est not in p.columns: continue
                glow_line(ax, x, p[est].values, C_ESTRUTURA[est],
                          label=NOME_CURTO[est], lw=2, ms=6)
            ax.set_xticks(x); ax.set_xticklabels(list(p.index), rotation=25, ha='right', fontsize=8)
            ax.legend(fontsize=7, loc='upper right')
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:,.0f}'))
    ax.set_title('Movimentacoes de Ordenacao', color=FG, fontsize=11, fontweight='bold')
    ax.set_ylabel('qtd', color=FG_DIM, fontsize=9)
    estilizar(ax)

    # ── Paineis [1,0..2] Por estrutura: barras de tempo ──────────────────
    for col, est in enumerate(ESTRUTURAS):
        ax = fig.add_subplot(gs[1, col])
        if not df_ord.empty and est in df_ord['estrut_base'].values:
            sub_e = df_ord[df_ord['estrut_base'] == est]
            alg_labels, alg_vals, alg_cores = [], [], []
            for alg in ORDEM_ALGO:
                sub_a = sub_e[sub_e['algoritmo'] == alg]
                if sub_a.empty: continue
                alg_vals.append(float(sub_a['tempoMs'].mean()))
                alg_labels.append(alg)
                alg_cores.append(C_ALGO.get(alg, '#fff'))
            if alg_vals:
                x_pos = np.arange(len(alg_labels))
                bars = ax.bar(x_pos, alg_vals, color=alg_cores,
                              width=0.65, edgecolor=BG, linewidth=1.5, zorder=3)
                # Marcar melhor
                min_idx = alg_vals.index(min(alg_vals))
                ax.bar(min_idx, alg_vals[min_idx], color=alg_cores[min_idx],
                       width=0.65, edgecolor=ACCENT, linewidth=2.5, zorder=4)
                max_v = max(alg_vals) or 1
                for b, v in zip(bars, alg_vals):
                    ax.text(b.get_x() + b.get_width() / 2, v + max_v * 0.01,
                            f'{v:.0f}', ha='center', fontsize=7, color=FG)
                ax.set_xticks(x_pos)
                ax.set_xticklabels(alg_labels, rotation=30, ha='right', fontsize=8)
        ax.set_title(f'Tempo — {NOME_CURTO.get(est, est)}',
                     color=C_ESTRUTURA.get(est, FG), fontsize=10, fontweight='bold')
        ax.set_ylabel('ms', color=FG_DIM, fontsize=9)
        estilizar(ax)

    # ── Painel [2,0] Busca: tempo ────────────────────────────────────────
    ax = fig.add_subplot(gs[2, 0])
    metodos_busca = ['Sequencial', 'Binaria', 'BST', 'AVL']
    if not buscas.empty:
        x = np.arange(len(metodos_busca))
        y_vals = [float(buscas[buscas['estrutura'] == m]['tempoMs'].mean())
                  if not buscas[buscas['estrutura'] == m].empty else 0
                  for m in metodos_busca]
        for i, (m, v) in enumerate(zip(metodos_busca, y_vals)):
            ax.bar(i, v, color=C_BUSCA.get(m, '#fff'), width=0.55,
                   edgecolor=BG, linewidth=1.5, zorder=3)
            if v > 0:
                ax.text(i, v + max(y_vals) * 0.02, f'{v:.4f}',
                        ha='center', fontsize=7.5, color=FG)
        glow_line(ax, x, y_vals, '#ffffff', lw=1.5, ms=5)
        ax.set_xticks(x); ax.set_xticklabels(metodos_busca, fontsize=9)
    ax.set_title('Busca: Tempo (ms)', color=FG, fontsize=11, fontweight='bold')
    ax.set_ylabel('ms', color=FG_DIM, fontsize=9)
    estilizar(ax)

    # ── Painel [2,1] Busca: comparacoes ─────────────────────────────────
    ax = fig.add_subplot(gs[2, 1])
    if not buscas.empty:
        x = np.arange(len(metodos_busca))
        y_vals = [float(buscas[buscas['estrutura'] == m]['comparacoes'].mean())
                  if not buscas[buscas['estrutura'] == m].empty else 0
                  for m in metodos_busca]
        for i, (m, v) in enumerate(zip(metodos_busca, y_vals)):
            ax.bar(i, v, color=C_BUSCA.get(m, '#fff'), width=0.55,
                   edgecolor=BG, linewidth=1.5, zorder=3)
            if v > 0:
                ax.text(i, v + max(y_vals) * 0.02, f'{v:,.0f}',
                        ha='center', fontsize=7.5, color=FG)
        glow_line(ax, x, y_vals, '#ffffff', lw=1.5, ms=5)
        ax.set_xticks(x); ax.set_xticklabels(metodos_busca, fontsize=9)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:,.0f}'))
    ax.set_title('Busca: Comparacoes', color=FG, fontsize=11, fontweight='bold')
    ax.set_ylabel('comparacoes', color=FG_DIM, fontsize=9)
    estilizar(ax)

    # ── Painel [2,2] Arvores: altura ─────────────────────────────────────
    ax = fig.add_subplot(gs[2, 2])
    arvores = ['BST', 'AVL']
    if not alt.empty:
        vals_h = [int(alt[alt['estrutura'] == a]['tempoMs'].mean())
                  if not alt[alt['estrutura'] == a].empty else 0
                  for a in arvores]
        x = np.arange(len(arvores))
        for i, (a, v) in enumerate(zip(arvores, vals_h)):
            ax.bar(i, v, color=C_BUSCA.get(a, '#fff'), width=0.4,
                   edgecolor=BG, linewidth=1.5, zorder=3)
            ax.text(i, v + max(vals_h) * 0.02, str(v),
                    ha='center', fontsize=11, color=FG, fontweight='bold')
        n_alt = int(alt['tamanhoN'].iloc[-1]) if len(alt) else 0
        if n_alt > 0:
            log2n = np.log2(n_alt)
            ax.axhline(log2n, color='#fff', lw=1.2, ls='--', alpha=0.3)
            ax.text(1.45, log2n + max(vals_h) * 0.01,
                    f'log2={log2n:.1f}', color='#fff', alpha=0.35, fontsize=8)
        ax.set_xticks(x); ax.set_xticklabels(arvores, fontsize=11)
    ax.set_title('Arvores: Altura (nos)', color=FG, fontsize=11, fontweight='bold')
    ax.set_ylabel('altura', color=FG_DIM, fontsize=9)
    estilizar(ax)

    salvar(fig, 'grafico_09_dashboard.png')

# ============================================================================
# EXECUCAO PRINCIPAL
# ============================================================================
if __name__ == '__main__':
    print('\n' + '=' * 62)
    print('  IMDb Benchmark — Gerador de Graficos v2.0 [Dark Tech]')
    print('=' * 62)

    setup_tema()
    df = carregar()

    print('\n  Gerando graficos...')
    g01_linha_tempo(df)
    g02_linha_comparacoes(df)
    g03_linha_movimentacoes(df)
    g04_grade_estruturas(df)
    g05_por_estrutura_linhas(df)
    g06_busca_tempo(df)
    g07_busca_comparacoes(df)
    g08_arvores(df)
    g09_dashboard(df)

    print('\n' + '=' * 62)
    graficos = [
        'grafico_01_tempo_ordenacao.png',
        'grafico_02_comparacoes_ordenacao.png',
        'grafico_03_movimentacoes_ordenacao.png',
        'grafico_04_grade_estruturas.png',
        'grafico_05_por_estrutura_linhas.png',
        'grafico_06_busca_tempo.png',
        'grafico_07_busca_comparacoes.png',
        'grafico_08_arvores_bst_avl.png',
        'grafico_09_dashboard.png',
    ]
    for f in graficos:
        status = '[OK]' if os.path.exists(f) else '[--] sem dados suficientes'
        print(f'  {status}  {f}')
    print('=' * 62 + '\n')
