import os
import time
import tracemalloc
from datetime import datetime

# ==============================================================================
# IMPLEMENTAÇÃO DOS ALGORITMOS DE ORDENAÇÃO
# ==============================================================================

# --- Timsort (Completo, das etapas anteriores) ---
MIN_MERGE = 32

def insertion_sort(arr, left, right):
    """Ordena uma fatia do array usando Binary Insertion Sort."""
    for i in range(left + 1, right + 1):
        key = arr[i]
        low, high = left, i - 1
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
    r = 0
    while n >= MIN_MERGE:
        r |= (n & 1)
        n >>= 1
    return n + r

def merge(arr, run1, run2):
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
    while len(run_stack) > 1:
        merge(arr, run_stack[-2], run_stack[-1])
        start_B, len_B = run_stack[-2]
        _, len_A = run_stack[-1]
        run_stack[-2] = (start_B, len_A + len_B)
        run_stack.pop()

def timsort(arr):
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

# --- Bubble Sort ---
def bubble_sort(arr):
    """Implementação padrão do Bubble Sort."""
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        # Otimização: se não houver trocas em uma passagem, a lista está ordenada.
        if not swapped:
            break

# --- Selection Sort ---
def selection_sort(arr):
    """Implementação padrão do Selection Sort."""
    n = len(arr)
    for i in range(n):
        # Encontra o índice do menor elemento restante
        min_idx = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j
        # Troca o menor elemento encontrado com o primeiro elemento da parte não ordenada
        arr[i], arr[min_idx] = arr[min_idx], arr[i]

# --- Insertion Sort (Otimizado) ---
def library_sort_implementation(arr, epsilon=0.5):
    """
    Implementação do Library Sort com otimização no deslocamento de elementos.
    Retorna uma nova lista ordenada.
    """
    import math
    import random

    n = len(arr)
    if n == 0:
        return []

    # --- Funções aninhadas ---
    def _rebalance(lib, num_elements):
        elements = [x for x in lib if x is not None]
        next_round_goal = min(num_elements * 2, n)
        target_space = math.ceil((1 + epsilon) * next_round_goal)
        target_space = min(target_space, len(lib))
        new_lib = [None] * len(lib)
        if not elements:
            return new_lib
        for i, elem in enumerate(elements):
            pos = math.floor(i * target_space / num_elements)
            new_lib[pos] = elem
        return new_lib

    def _binary_search_gapped(lib, elem, high_bound):
        """
        Busca binária que lida com lacunas.
        Garante que o índice retornado esteja sempre dentro dos limites.
        """
        low, high = 0, high_bound
        
        while low <= high:
            mid = (low + high) // 2
            
            # Procura o pivô (elemento não-nulo) mais próximo, à esquerda do meio
            pivot_idx = mid
            while pivot_idx >= low and lib[pivot_idx] is None:
                pivot_idx -= 1
            
            # Se não há pivô na metade esquerda, significa que devemos procurar na direita
            if pivot_idx < low:
                low = mid + 1
                continue

            # Comparação padrão da busca binária
            if lib[pivot_idx] < elem:
                low = pivot_idx + 1 # Começa a busca à direita do pivô
            else: # lib[pivot_idx] >= elem
                high = pivot_idx - 1 # Tenta encontrar uma posição ainda mais à esquerda
        
        # Ao final do laço, 'low' contém a posição correta para inserção.
        return low

    # --- Lógica principal ---
    shuffled_arr = arr[:]
    random.shuffle(shuffled_arr)
    lib_size = math.ceil((1 + epsilon) * n)
    library = [None] * lib_size
    num_inserted = 0
    round_goal = 1

    for elem in shuffled_arr:
        search_bound = min(math.ceil((1 + epsilon) * round_goal), lib_size - 1)
        pos = _binary_search_gapped(library, elem, search_bound)

        if pos >= lib_size:
            pos = lib_size - 1

        if library[pos] is None:
            library[pos] = elem
        else:
            gap_finder = pos
            while gap_finder < lib_size and library[gap_finder] is not None:
                gap_finder += 1
            
            if gap_finder == lib_size:
                gap_finder -= 1 # Fallback se não encontrar lacuna
            
            # --- MELHORIA CRÍTICA AQUI ---
            # Usa slicing para deslocar o bloco de elementos de uma só vez.
            # É muito mais rápido que um loop em Python.
            library[pos + 1 : gap_finder + 1] = library[pos : gap_finder]
            library[pos] = elem
        
        num_inserted += 1
        if num_inserted == round_goal and num_inserted < n:
            library = _rebalance(library, num_inserted)
            round_goal *= 2
            
    return [x for x in library if x is not None]

def library_sort_wrapper(arr):
    """
    Wrapper para o Library Sort. Esta função é "in-place" para se adequar
    ao benchmark, modificando a lista original com o resultado.
    """
    sorted_arr = library_sort_implementation(arr)
    # Modifica a lista original para refletir o resultado ordenado
    arr[:] = sorted_arr

def insertion_sort_test(arr):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1

        # Move elements of arr[0..i-1], that are
        # greater than key, to one position ahead
        # of their current position
        while j >= 0 and key < arr[j]:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
# ==============================================================================
# ESTRUTURA DE BENCHMARK
# ==============================================================================

def carregar_conjuntos_de_teste(diretorio_principal):
    """Percorre e carrega os conjuntos de teste."""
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
# ORQUESTRAÇÃO FINAL
# ==============================================================================

def main():
    """
    Função principal que executa o benchmark comparativo e salva os resultados.
    """
    arquivo_resultados = "comparativo_final.csv"
    diretorio_dados = "conjuntos_de_teste"

    # Define os algoritmos que serão testados
    algoritmos_a_testar = {
        "timsort": timsort,
        "bubble_sort": bubble_sort,
        "selection_sort": selection_sort,
        "insertion_sort": insertion_sort_test,
        "insertion_sort_otimizado": library_sort_wrapper
    }

    # Escreve o cabeçalho no arquivo de resultados se ele não existir
    if not os.path.exists(arquivo_resultados):
        with open(arquivo_resultados, 'w') as f:
            f.write("data_hora,algoritmo,tipo_dado,tamanho_dado,tempo_s,pico_memoria_kb,memoria_final_kb\n")

    print("Iniciando benchmark comparativo...")

    # Itera sobre todos os conjuntos de teste
    for tipo, tamanho, dados in carregar_conjuntos_de_teste(diretorio_dados):
        print(f"\n--- Processando conjunto: {tipo} com {tamanho} itens ---")

        # Itera sobre cada algoritmo a ser testado
        for nome_algo, funcao_algo in algoritmos_a_testar.items():
            
            # Pula algoritmos lentos para entradas muito grandes para economizar tempo
            if tamanho > 10000 and nome_algo in ["bubble_sort", "selection_sort", "insertion_sort_test", "insertion_sort"]:
                print(f"  > Pulando '{nome_algo}' (muito lento para este tamanho de entrada).")
                continue
            
            if tamanho > 10000 and tipo == "poucos_unicos" and nome_algo == "insertion_sort_otimizado":
                print(f"  > Pulando '{nome_algo}' (muito lento para este tamanho de entrada).")
                continue

            print(f"  > Testando com '{nome_algo}'...")
            
            # Roda o benchmark
            tempo, pico_mem, mem_final = medir_desempenho(funcao_algo, dados)

            # Prepara a linha de resultado
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            linha_resultado = (
                f"{timestamp},"
                f"{nome_algo},"
                f"{tipo},"
                f"{tamanho},"
                f"{tempo:.6f},"
                f"{pico_mem:.2f},"
                f"{mem_final:.2f}\n"
            )

            # Salva a linha no arquivo
            with open(arquivo_resultados, 'a') as f:
                f.write(linha_resultado)
            
            print(f"    - Tempo: {tempo:.4f} s | Pico Mem.: {pico_mem:.2f} KB")

    print(f"\nBenchmark concluído! Resultados salvos em '{arquivo_resultados}'.")


# --- PONTO DE ENTRADA DO SCRIPT ---
if __name__ == "__main__":
    main()