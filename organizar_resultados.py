import pandas as pd

# --- CONFIGURAÇÕES ---
# Nome do arquivo de entrada que você quer organizar
ARQUIVO_ENTRADA = "resultados_benchmark_comparativo.csv"

# Nome do novo arquivo que será criado com os dados organizados
ARQUIVO_SAIDA = "resultados_organizados_algoritmo.csv"


def organizar_csv():
    """
    Lê um arquivo CSV de benchmark, organiza as linhas e salva em um novo arquivo.
    """
    print(f"Carregando dados de '{ARQUIVO_ENTRADA}'...")
    try:
        # Carrega o arquivo CSV para um DataFrame do pandas
        df = pd.read_csv(ARQUIVO_ENTRADA)
    except FileNotFoundError:
        print(f"ERRO: O arquivo '{ARQUIVO_ENTRADA}' não foi encontrado.")
        return

    print("Organizando os dados...")
    # Define a ordem de organização das colunas:
    # 1. Primeiro, agrupa por tipo de dado (aleatorio, ordenado, etc.)
    # 2. Depois, por algoritmo (bubble_sort, timsort, etc.)
    # 3. Por último, por tamanho (1000, 10000, etc.)
    colunas_para_organizar = ['algoritmo']
    
    # Aplica a organização
    df_organizado = df.sort_values(by=colunas_para_organizar)

    print(f"Salvando os dados organizados em '{ARQUIVO_SAIDA}'...")
    # Salva o DataFrame organizado em um novo arquivo CSV.
    # O 'index=False' evita que o pandas adicione uma coluna de índice extra.
    df_organizado.to_csv(ARQUIVO_SAIDA, index=False)

    print("\nArquivo organizado com sucesso!")
    print(f"Verifique o arquivo '{ARQUIVO_SAIDA}'.")


# --- PONTO DE ENTRADA DO SCRIPT ---
if __name__ == "__main__":
    organizar_csv()