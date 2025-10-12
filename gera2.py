import random
import os

# --- CONFIGURAÇÕES GERAIS ---
# Defina os 4 tamanhos de lista que você deseja gerar
TAMANHOS = [1000, 10000, 100000, 1000000, 10000000]

# Diretório principal onde os conjuntos de dados serão salvos
DIRETORIO_PRINCIPAL = "conjuntos_de_teste"


# --- FUNÇÕES GERADORAS DE DADOS ---

def gerar_ordenado(tamanho):
    """Gera uma lista de inteiros em ordem crescente."""
    return list(range(tamanho))

def gerar_ordem_decrescente(tamanho):
    """Gera uma lista de inteiros em ordem decrescente."""
    return list(range(tamanho - 1, -1, -1))

def gerar_aleatorio(tamanho):
    """Gera uma lista de inteiros completamente aleatória."""
    dados = list(range(tamanho))
    random.shuffle(dados)
    return dados

def gerar_parcialmente_ordenado(tamanho, porcentagem_desordenada=0.1):
    """
    Gera uma lista quase ordenada, com uma porcentagem de elementos trocados.
    """
    dados = list(range(tamanho))
    num_trocas = int(tamanho * porcentagem_desordenada / 2)

    for _ in range(num_trocas):
        idx1 = random.randint(0, tamanho - 1)
        idx2 = random.randint(0, tamanho - 1)
        dados[idx1], dados[idx2] = dados[idx2], dados[idx1]
    return dados

def gerar_poucos_unicos(tamanho, num_unicos=10):
    """Gera uma lista com alta taxa de repetição de valores (ex: 1 a 10)."""
    return [random.randint(1, num_unicos) for _ in range(tamanho)]

def gerar_dente_de_serra(tamanho, largura_dente=50):
    """
    Gera uma lista com padrão crescente e decrescente alternado.
    Ex: [0,1,2,3,2,1,0,1,2,3...]
    """
    dados = []
    i = 0
    while len(dados) < tamanho:
        # Sequência crescente
        for j in range(largura_dente):
            if len(dados) < tamanho:
                dados.append(i + j)
        # Sequência decrescente
        for j in range(largura_dente - 1, -1, -1):
            if len(dados) < tamanho:
                dados.append(i + j)
        i += largura_dente
    return dados

def gerar_bloco_aleatorio(tamanho, porcentagem_bloco=0.3):
    """
    Gera uma lista ordenada com um bloco de dados aleatórios no meio.
    """
    dados = list(range(tamanho))
    tamanho_bloco = int(tamanho * porcentagem_bloco)
    inicio_bloco = (tamanho - tamanho_bloco) // 2
    fim_bloco = inicio_bloco + tamanho_bloco

    bloco = dados[inicio_bloco:fim_bloco]
    random.shuffle(bloco)
    dados[inicio_bloco:fim_bloco] = bloco
    return dados

# --- FUNÇÃO PRINCIPAL PARA GERAR E SALVAR OS ARQUIVOS ---

def salvar_lista_em_arquivo(caminho, dados):
    """Salva uma lista de números em um arquivo de texto, um número por linha."""
    with open(caminho, 'w') as f:
        for item in dados:
            f.write(f"{item}\n")

def main():
    """
    Orquestra a criação dos diretórios e a geração de todos os conjuntos de dados.
    """
    # Mapeia nomes de configuração para suas respectivas funções geradoras
    configuracoes = {
        "ordenado": gerar_ordenado,
        "decrescente": gerar_ordem_decrescente,
        "aleatorio": gerar_aleatorio,
        "parcialmente_ordenado": gerar_parcialmente_ordenado,
        "poucos_unicos": gerar_poucos_unicos,
        "dente_de_serra": gerar_dente_de_serra,
        "bloco_aleatorio": gerar_bloco_aleatorio
    }

    # Cria o diretório principal se não existir
    if not os.path.exists(DIRETORIO_PRINCIPAL):
        os.makedirs(DIRETORIO_PRINCIPAL)
        print(f"Diretório '{DIRETORIO_PRINCIPAL}' criado.")

    print("Iniciando a geração dos conjuntos de dados...")

    # Itera sobre cada configuração e cada tamanho
    for nome_config, funcao_geradora in configuracoes.items():
        # Cria a subpasta para a configuração
        caminho_subpasta = os.path.join(DIRETORIO_PRINCIPAL, nome_config)
        if not os.path.exists(caminho_subpasta):
            os.makedirs(caminho_subpasta)

        print(f"\n--- Gerando conjuntos para a configuração: '{nome_config}' ---")

        for tamanho in TAMANHOS:
            print(f"  Gerando conjunto de {tamanho} itens...")
            
            # Gera os dados
            dados_gerados = funcao_geradora(tamanho)
            
            # Define o nome do arquivo
            nome_arquivo = f"{nome_config}_{tamanho}.txt"
            caminho_arquivo = os.path.join(caminho_subpasta, nome_arquivo)
            
            # Salva os dados no arquivo
            salvar_lista_em_arquivo(caminho_arquivo, dados_gerados)
            print(f"  > Salvo em: {caminho_arquivo}")

    print("\nTodos os conjuntos de dados foram gerados com sucesso!")


# --- PONTO DE ENTRADA DO SCRIPT ---

if __name__ == "__main__":
    main()