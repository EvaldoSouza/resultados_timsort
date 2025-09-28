import os
import time
import tracemalloc
from datetime import datetime

# ==============================================================================
# PASSO 1: ESTRUTURA DO PROJETO E LEITURA DOS DADOS
# ==============================================================================
def carregar_conjuntos_de_teste(diretorio_principal):
    """
    Percorre o diretório principal, encontra os arquivos de teste .txt,
    e carrega seus dados um por um.
    Retorna (yields) uma tupla: (tipo_do_dado, tamanho, dados)
    """
    print(f"Buscando conjuntos de teste em '{diretorio_principal}'...")
    if not os.path.exists(diretorio_principal):
        print(f"ERRO: O diretório '{diretorio_principal}' não foi encontrado.")
        return

    for subdir, _, arquivos in os.walk(diretorio_principal):
        for nome_arquivo in sorted(arquivos):
            if nome_arquivo.endswith(".txt"):
                caminho_completo = os.path.join(subdir, nome_arquivo)
                try:
                    partes = nome_arquivo.replace('.txt', '').split('_')
                    tipo_do_dado = "_".join(partes[:-1])
                    tamanho = int(partes[-1])
                except (ValueError, IndexError):
                    continue
                
                with open(caminho_completo, 'r') as f:
                    dados = [int(line.strip()) for line in f]
                
                yield tipo_do_dado, tamanho, dados

# ==============================================================================
# PASSOS 2, 3 e 4: IMPLEMENTAÇÃO COMPLETA DO TIMSORT
# ==============================================================================
MIN_MERGE = 32

def insertion_sort(arr, left, right):
    """Ordena uma fatia do array usando Binary Insertion Sort."""
    for i in range(left + 1, right + 1):
        key = arr[i]
        low, high = left, i - 1
        loc = i
        while low <= high:
            mid = (low + high) // 2
            if arr[mid] > key: high = mid - 1
            else: low = mid + 1
        loc = low
        
        temp = arr[i]
        j = i - 1
        while j >= loc:
            arr[j + 1] = arr[j]
            j -= 1
        arr[loc] = temp

def calc_minrun(n):
    """Calcula o minrun para um dado tamanho de array 'n'."""
    r = 0
    while n >= MIN_MERGE:
        r |= (n & 1)
        n >>= 1
    return n + r

def merge(arr, run1, run2):
    """Mescla duas runs adjacentes."""
    start1, len1 = run1
    start2, len2 = run2
    temp = arr[start1 : start1 + len1]
    p_temp, p_arr, p_write = 0, start2, start1

    while p_temp < len1 and p_arr < start2 + len2:
        if temp[p_temp] <= arr[p_arr]:
            arr[p_write] = temp[p_temp]
            p_temp += 1
        else:
            arr[p_write] = arr[p_arr]
            p_arr += 1
        p_write += 1

    while p_temp < len1:
        arr[p_write] = temp[p_temp]
        p_temp += 1
        p_write += 1

def merge_collapse(arr, run_stack):
    """Verifica e mescla as runs na pilha para manter o equilíbrio."""
    while len(run_stack) >= 2:
        start_A, len_A = run_stack[-1]
        start_B, len_B = run_stack[-2]
        
        if len_B <= len_A:
            merge(arr, run_stack[-2], run_stack[-1])
            run_stack[-2] = (start_B, len_A + len_B)
            run_stack.pop()
            continue
        
        if len(run_stack) >= 3:
            start_C, len_C = run_stack[-3]
            if len_C <= len_B + len_A:
                if len_C < len_A:
                    merge(arr, run_stack[-3], run_stack[-2])
                    run_stack[-3] = (start_C, len_B + len_C)
                    run_stack.pop(-2)
                else:
                    merge(arr, run_stack[-2], run_stack[-1])
                    run_stack[-2] = (start_B, len_A + len_B)
                    run_stack.pop()
                continue
        break

def merge_force_collapse(arr, run_stack):
    """Mescla todas as runs restantes na pilha."""
    while len(run_stack) > 1:
        merge(arr, run_stack[-2], run_stack[-1])
        start_B, len_B = run_stack[-2]
        _, len_A = run_stack[-1]
        run_stack[-2] = (start_B, len_A + len_B)
        run_stack.pop()

def timsort(arr):
    """Função principal que aplica o algoritmo Timsort."""
    n = len(arr)
    if n < 64:
        insertion_sort(arr, 0, n - 1)
        return

    minrun = calc_minrun(n)
    run_stack = []
    i = 0
    while i < n:
        start = i
        if i + 1 < n:
            if arr[i] <= arr[i+1]:
                i += 2
                while i < n and arr[i-1] <= arr[i]: i += 1
            else:
                i += 2
                while i < n and arr[i-1] > arr[i]: i += 1
                end_reverse, left_reverse = i - 1, start
                while left_reverse < end_reverse:
                    arr[left_reverse], arr[end_reverse] = arr[end_reverse], arr[left_reverse]
                    left_reverse += 1; end_reverse -= 1
        else:
            i += 1

        current_len = i - start
        if current_len < minrun:
            new_len = min(minrun, n - start)
            insertion_sort(arr, start, start + new_len - 1)
            i = start + new_len
            current_len = new_len

        run_stack.append((start, current_len))
        merge_collapse(arr, run_stack)
        
    merge_force_collapse(arr, run_stack)

# ==============================================================================
# PASSO 5: MEDIÇÃO DE DESEMPENHO
# ==============================================================================
def medir_desempenho(funcao_sort, dados):
    """Executa e mede o desempenho de uma função de ordenação."""
    dados_para_ordenar = list(dados)
    tracemalloc.start()
    inicio = time.perf_counter()
    
    funcao_sort(dados_para_ordenar)
    
    fim = time.perf_counter()
    memoria_atual_bytes, pico_memoria_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    tempo_execucao_seg = fim - inicio
    pico_memoria_kb = pico_memoria_bytes / 1024
    memoria_atual_kb = memoria_atual_bytes / 1024
    
    return tempo_execucao_seg, pico_memoria_kb, memoria_atual_kb

# ==============================================================================
# PASSO 6: ORQUESTRAÇÃO E SALVAMENTO DOS RESULTADOS
# ==============================================================================
def main():
    """
    Função principal que executa o benchmark completo e salva os resultados.
    """
    arquivo_resultados = "resultados_benchmark.csv"
    diretorio_dados = "conjuntos_de_teste"

    # Escreve o cabeçalho no arquivo de resultados se ele não existir
    if not os.path.exists(arquivo_resultados):
        with open(arquivo_resultados, 'w') as f:
            f.write("data_hora,tipo_dado,tamanho_dado,tempo_s,pico_memoria_kb,memoria_final_kb\n")

    # Itera sobre todos os conjuntos de teste
    for tipo, tamanho, dados in carregar_conjuntos_de_teste(diretorio_dados):
        print(f"--- Processando: {tipo} com {tamanho} itens ---")

        # Roda o benchmark
        tempo, pico_mem, mem_final = medir_desempenho(timsort, dados)

        # Prepara a linha de resultado
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        linha_resultado = (
            f"{timestamp},"
            f"{tipo},"
            f"{tamanho},"
            f"{tempo:.6f},"
            f"{pico_mem:.2f},"
            f"{mem_final:.2f}\n"
        )

        # Salva a linha no arquivo
        with open(arquivo_resultados, 'a') as f:
            f.write(linha_resultado)

        print(f"  > Tempo      : {tempo:.4f} s")
        print(f"  > Pico Mem.  : {pico_mem:.2f} KB")
        print("-" * (len(tipo) + len(str(tamanho)) + 24))


    print(f"\nBenchmark concluído! Resultados salvos em '{arquivo_resultados}'.")

# --- PONTO DE ENTRADA DO SCRIPT ---
if __name__ == "__main__":
    main()