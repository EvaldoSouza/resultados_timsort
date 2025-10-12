import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# --- CONFIGURAÇÕES GERAIS ---
ARQUIVO_CSV = "comparativo_final_C.csv"
DIRETORIO_GRAFICOS = "graficos_C"
ORDEM_ALGORITMOS = [
    "timsort",
    "insertionSort", 
    "selectionSort", 
    "bubbleSort"
]
TAMANHO_MEDIO_COMPLETO = 1000000
TAMANHO_FOCO_MEMORIA = 1000000

def gerar_graficos_de_linha(df):
    """Gera gráficos de linha para Tempo e Memória vs. Tamanho da Entrada."""
    print("--- Gerando Gráficos de Linha (Performance vs. Tamanho) ---")
    tipos_de_dado = df['tipo_dado'].unique()

    for tipo in tipos_de_dado:
        print(f"  > Processando tipo de dado: '{tipo}'")
        df_filtrado = df[df['tipo_dado'] == tipo]

        # Gráfico de Tempo
        plt.figure(figsize=(14, 8))
        ax = sns.lineplot(data=df_filtrado, x='tamanho_dado', y='tempo_s', hue='algoritmo', style='algoritmo', marker='o', markersize=8)
        ax.set_title(f'Tempo de Execução vs. Tamanho da Entrada (Dados: {tipo.replace("_", " ").title()})', fontsize=16)
        ax.set_xlabel('Tamanho da Entrada (N)', fontsize=12)
        ax.set_ylabel('Tempo de Execução (segundos)', fontsize=12)
        ax.set_xscale('log'); ax.set_yscale('log')
        ax.legend(title='Algoritmo')
        plt.tight_layout()
        plt.savefig(os.path.join(DIRETORIO_GRAFICOS, f'linha_tempo_vs_tamanho_{tipo}.png'))
        plt.close()

        # Gráfico de Memória
        plt.figure(figsize=(12, 7))
        ax = sns.lineplot(data=df_filtrado, x='tamanho_dado', y='pico_memoria_kb', hue='algoritmo', style='algoritmo', marker='o', markersize=8)
        ax.set_title(f'Pico de Memória vs. Tamanho da Entrada (Dados: {tipo.replace("_", " ").title()})', fontsize=16)
        ax.set_xlabel('Tamanho da Entrada (N)', fontsize=12)
        ax.set_ylabel('Pico de Memória (KB)', fontsize=12)
        ax.set_xscale('log')
        if df_filtrado['pico_memoria_kb'].max() / (df_filtrado['pico_memoria_kb'].min() + 1) > 100:
             ax.set_yscale('log')
        plt.tight_layout()
        plt.savefig(os.path.join(DIRETORIO_GRAFICOS, f'linha_memoria_vs_tamanho_{tipo}.png'))
        plt.close()

def gerar_graficos_de_barras_comparativos(df):
    """Gera gráficos de barras comparando os algoritmos em tamanhos específicos."""
    print("\n--- Gerando Gráficos de Barras (Comparativos Gerais) ---")
    
    # Gráfico 1: Comparativo COMPLETO para tamanho MÉDIO
    print(f"  > Processando comparativo completo para N = {TAMANHO_MEDIO_COMPLETO}")
    df_medio = df[df['tamanho_dado'] == TAMANHO_MEDIO_COMPLETO]
    if not df_medio.empty:
        plt.figure(figsize=(20, 14))
        ax = sns.barplot(data=df_medio, x='tipo_dado', y='tempo_s', hue='algoritmo')
        ax.set_title(f'Comparativo de Tempo de Execução para N = {TAMANHO_MEDIO_COMPLETO}', fontsize=16)
        ax.set_xlabel('Tipo de Entrada', fontsize=12)
        ax.set_ylabel('Tempo de Execução (segundos) - Escala Logarítmica', fontsize=12)
        ax.set_yscale('log')
        plt.xticks(rotation=45, ha='right')
        ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left')
        plt.subplots_adjust(right=0.8)
        plt.savefig(os.path.join(DIRETORIO_GRAFICOS, f'barra_comparativo_completo_tempo.png'))
        plt.close()

    # Gráfico 2: Comparativo de ALTA PERFORMANCE para tamanho MÁXIMO
    tamanho_maximo = df['tamanho_dado'].max()
    print(f"  > Processando comparativo de escalabilidade para N = {tamanho_maximo}")
    df_maior = df[df['tamanho_dado'] == tamanho_maximo]
    if not df_maior.empty:
        plt.figure(figsize=(14, 8))
        ax = sns.barplot(data=df_maior, x='tipo_dado', y='tempo_s', hue='algoritmo')
        ax.set_title(f'Comparativo de Alta Performance para N = {tamanho_maximo}', fontsize=16)
        ax.set_xlabel('Tipo de Entrada', fontsize=12)
        ax.set_ylabel('Tempo de Execução (segundos)', fontsize=12)
        plt.xticks(rotation=45, ha='right')
        ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left')
        plt.subplots_adjust(right=0.8)
        plt.savefig(os.path.join(DIRETORIO_GRAFICOS, f'barra_comparativo_escalabilidade_tempo.png'))
        plt.close()

def gerar_graficos_de_memoria_especificos(df):
    """Gera os gráficos de barras focados em memória."""
    print("\n--- Gerando Gráficos de Barras (Memória) ---")

    # Gráfico 1: Pico de Memória para N = 10.000 (TODOS)
    print(f"  > Processando memória para N = {TAMANHO_MEDIO_COMPLETO}")
    df_10k = df[df['tamanho_dado'] == TAMANHO_MEDIO_COMPLETO]
    if not df_10k.empty:
        plt.figure(figsize=(18, 10))
        ax = sns.barplot(data=df_10k, x='tipo_dado', y='pico_memoria_kb', hue='algoritmo')
        ax.set_title(f'Pico de Memória para N = {TAMANHO_MEDIO_COMPLETO}', fontsize=16)
        ax.set_xlabel('Tipo de Entrada', fontsize=12)
        ax.set_ylabel('Pico de Memória (KB)', fontsize=12)
        plt.xticks(rotation=45, ha='right')
        ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left')
        plt.subplots_adjust(right=0.8)
        plt.savefig(os.path.join(DIRETORIO_GRAFICOS, f'barra_memoria_completo_{TAMANHO_MEDIO_COMPLETO}.png'))
        plt.close()

    # Gráfico 2: Pico de Memória para N = 100.000 (TIMSORT VS INSERTION)
    print(f"  > Processando memória para N = {TAMANHO_FOCO_MEMORIA}")
    algoritmos_selecionados = ['timsort', 'insertion_sort_otimizado', 'library_sort']
    df_100k = df[(df['tamanho_dado'] == TAMANHO_FOCO_MEMORIA) & (df['algoritmo'].isin(algoritmos_selecionados))]
    if not df_100k.empty:
        plt.figure(figsize=(14, 8))
        ax = sns.barplot(data=df_100k, x='tipo_dado', y='pico_memoria_kb', hue='algoritmo')
        ax.set_title(f'Pico de Memória (Algoritmos Rápidos) para N = {TAMANHO_FOCO_MEMORIA}', fontsize=16)
        ax.set_xlabel('Tipo de Entrada', fontsize=12)
        ax.set_ylabel('Pico de Memória (KB)', fontsize=12)
        plt.xticks(rotation=45, ha='right')
        ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left')
        plt.subplots_adjust(right=0.8)
        plt.savefig(os.path.join(DIRETORIO_GRAFICOS, f'barra_memoria_rapidos_{TAMANHO_FOCO_MEMORIA}.png'))
        plt.close()


def main():
    """Função principal que orquestra todo o processo."""
    try:
        df = pd.read_csv(ARQUIVO_CSV)
    except FileNotFoundError:
        print(f"ERRO: O arquivo '{ARQUIVO_CSV}' não foi encontrado.")
        return

    if not os.path.exists(DIRETORIO_GRAFICOS):
        os.makedirs(DIRETORIO_GRAFICOS)

    sns.set_theme(style="whitegrid")
    df = df[df['tamanho_dado'] != 10000000]
    df['algoritmo'] = pd.Categorical(df['algoritmo'], categories=ORDEM_ALGORITMOS, ordered=True)
    df.sort_values('algoritmo', inplace=True)

    # Chama cada função geradora de gráficos
    gerar_graficos_de_linha(df)
    gerar_graficos_de_barras_comparativos(df)
    gerar_graficos_de_memoria_especificos(df)

    print("\nProcesso finalizado. Todos os gráficos foram salvos na pasta 'graficos'.")

if __name__ == "__main__":
    main()