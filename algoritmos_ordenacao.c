#include <stdio.h>
#include <stdlib.h>
#include <string.h> // Para memcpy e memmove
#include <limits.h> // Para INT_MIN no Library Sort
#include <math.h>   // Para ceil e floor no Library Sort

#include "algoritmos_ordenacao.h"

// --- Funções Auxiliares Comuns ---

void swap(int* a, int* b) {
    int temp = *a;
    *a = *b;
    *b = temp;
}

// ==============================================================================
// 1. BUBBLE SORT
// ==============================================================================
void bubbleSort(int arr[], int n) {
    for (int i = 0; i < n - 1; i++) {
        int swapped = 0;
        for (int j = 0; j < n - i - 1; j++) {
            if (arr[j] > arr[j + 1]) {
                swap(&arr[j], &arr[j + 1]);
                swapped = 1;
            }
        }
        if (!swapped) {
            break; // Otimização
        }
    }
}

// ==============================================================================
// 2. SELECTION SORT
// ==============================================================================
void selectionSort(int arr[], int n) {
    for (int i = 0; i < n - 1; i++) {
        int min_idx = i;
        for (int j = i + 1; j < n; j++) {
            if (arr[j] < arr[min_idx]) {
                min_idx = j;
            }
        }
        if (min_idx != i) {
            swap(&arr[i], &arr[min_idx]);
        }
    }
}

// ==============================================================================
// 3. INSERTION SORT
// ==============================================================================
void insertionSort(int arr[], int n) {
    for (int i = 1; i < n; i++) {
        int key = arr[i];
        int j = i - 1;
        while (j >= 0 && arr[j] > key) {
            arr[j + 1] = arr[j];
            j = j - 1;
        }
        arr[j + 1] = key;
    }
}

// Função de Insertion Sort para um intervalo (usada no Timsort)
void insertionSortRange(int arr[], int left, int right) {
    for (int i = left + 1; i <= right; i++) {
        int temp = arr[i];
        int j = i - 1;
        while (j >= left && arr[j] > temp) {
            arr[j + 1] = arr[j];
            j--;
        }
        arr[j + 1] = temp;
    }
}

// ==============================================================================
// 4. TIMSORT
// ==============================================================================
#define MIN_MERGE 32

// Estrutura para representar um "run" na pilha do Timsort
typedef struct {
    int start;
    int len;
} Run;

// Calcula o minrun para o Timsort
int calc_minrun(int n) {
    int r = 0;
    while (n >= MIN_MERGE) {
        r |= (n & 1);
        n >>= 1;
    }
    return n + r;
}

// Função de merge para Timsort
void merge(int arr[], const Run* run1, const Run* run2) {
    int start1 = run1->start;
    int len1 = run1->len;
    int start2 = run2->start;
    int len2 = run2->len;

    int* temp = (int*)malloc(len1 * sizeof(int));
    if (temp == NULL) {
        // Falha na alocação de memória, idealmente deveria ser tratada
        return;
    }
    memcpy(temp, &arr[start1], len1 * sizeof(int));

    int p_temp = 0, p_arr = start2, p_write = start1;

    while (p_temp < len1 && p_arr < start2 + len2) {
        if (temp[p_temp] <= arr[p_arr]) {
            arr[p_write++] = temp[p_temp++];
        } else {
            arr[p_write++] = arr[p_arr++];
        }
    }

    while (p_temp < len1) {
        arr[p_write++] = temp[p_temp++];
    }
    // Os elementos restantes de arr já estão no lugar

    free(temp);
}


void timsort(int arr[], int n) {
    if (n < 64) {
        insertionSortRange(arr, 0, n - 1);
        return;
    }

    int minrun = calc_minrun(n);
    
    // A pilha de runs
    Run run_stack[100]; // Pilha estática, suficiente para arrays muito grandes
    int stack_size = 0;

    int i = 0;
    while (i < n) {
        int start = i;
        i++;
        if (i < n) {
            if (arr[i-1] <= arr[i]) {
                i++;
                while (i < n && arr[i-1] <= arr[i]) i++;
            } else {
                i++;
                while (i < n && arr[i-1] > arr[i]) i++;
                // Inverte a run descendente
                int left = start, right = i - 1;
                while (left < right) {
                    swap(&arr[left++], &arr[right--]);
                }
            }
        }
        
        int current_len = i - start;
        if (current_len < minrun) {
            int new_len = n - start < minrun ? n - start : minrun;
            insertionSortRange(arr, start, start + new_len - 1);
            current_len = new_len;
            i = start + new_len;
        }

        // Empilha o novo run
        run_stack[stack_size].start = start;
        run_stack[stack_size].len = current_len;
        stack_size++;

        // Lógica de merge_collapse
        while (stack_size >= 2) {
            int len_A = run_stack[stack_size - 1].len;
            int len_B = run_stack[stack_size - 2].len;
            
            if (len_B <= len_A) {
                merge(arr, &run_stack[stack_size - 2], &run_stack[stack_size - 1]);
                run_stack[stack_size - 2].len += len_A;
                stack_size--;
                continue;
            }
            if (stack_size >= 3) {
                int len_C = run_stack[stack_size - 3].len;
                if (len_C <= len_B + len_A) {
                    if (len_C < len_A) {
                         merge(arr, &run_stack[stack_size - 3], &run_stack[stack_size - 2]);
                         run_stack[stack_size - 3].len += len_B;
                         run_stack[stack_size - 2] = run_stack[stack_size - 1]; // Move A para a posição de B
                         stack_size--;
                    } else {
                        merge(arr, &run_stack[stack_size - 2], &run_stack[stack_size - 1]);
                        run_stack[stack_size - 2].len += len_A;
                        stack_size--;
                    }
                    continue;
                }
            }
            break;
        }
    }

    // Lógica de merge_force_collapse
    while (stack_size > 1) {
        merge(arr, &run_stack[stack_size - 2], &run_stack[stack_size - 1]);
        run_stack[stack_size - 2].len += run_stack[stack_size - 1].len;
        stack_size--;
    }
}

// ==============================================================================
// 5. LIBRARY SORT (INSERTION SORT OTIMIZADO)
// ==============================================================================
#define EPSILON 0.5
#define SENTINEL INT_MIN

// Função para embaralhar o array (Fisher-Yates)
void shuffleArray(int arr[], int n) {
    if (n > 1) {
        for (int i = n - 1; i > 0; i--) {
            int j = rand() % (i + 1);
            swap(&arr[i], &arr[j]);
        }
    }
}

// Busca binária que lida com lacunas (sentinelas)
int binarySearchGapped(const int lib[], int elem, int high_bound) {
    int low = 0, high = high_bound;
    while (low <= high) {
        int mid = low + (high - low) / 2;
        int pivot_idx = mid;
        while (pivot_idx >= low && lib[pivot_idx] == SENTINEL) {
            pivot_idx--;
        }

        if (pivot_idx < low) {
            low = mid + 1;
            continue;
        }

        if (lib[pivot_idx] < elem) {
            low = pivot_idx + 1;
        } else {
            high = pivot_idx - 1;
        }
    }
    return low;
}


int* librarySort(const int arr[], int n) {
    if (n == 0) return NULL;

    // --- Lógica principal ---
    int* shuffled_arr = (int*)malloc(n * sizeof(int));
    if (!shuffled_arr) return NULL;
    memcpy(shuffled_arr, arr, n * sizeof(int));
    shuffleArray(shuffled_arr, n);

    size_t lib_size = ceil((1 + EPSILON) * n);
    int* library = (int*)malloc(lib_size * sizeof(int));
    if (!library) {
        free(shuffled_arr);
        return NULL;
    }
    for (size_t i = 0; i < lib_size; i++) {
        library[i] = SENTINEL;
    }

    int num_inserted = 0;
    int round_goal = 1;

    for (int k = 0; k < n; k++) {
        int elem = shuffled_arr[k];
        
        int search_bound = (int)ceil((1 + EPSILON) * round_goal);
        if(search_bound >= lib_size) search_bound = lib_size - 1;

        int pos = binarySearchGapped(library, elem, search_bound);
        if (pos >= lib_size) pos = lib_size - 1;

        if (library[pos] == SENTINEL) {
            library[pos] = elem;
        } else {
            int gap_finder = pos;
            while (gap_finder < lib_size && library[gap_finder] != SENTINEL) {
                gap_finder++;
            }
            if (gap_finder == lib_size) {
                 gap_finder = pos-1;
                 while(gap_finder >= 0 && library[gap_finder] != SENTINEL) {
                    gap_finder--;
                 }
                 if(gap_finder < 0) { // Sem espaço, falha
                    // Este caso indica que o EPSILON pode ser muito pequeno ou erro de lógica
                    // Para robustez, inserimos no final e rebalanceamos
                    int last_pos = lib_size - 1;
                    while(last_pos >= 0 && library[last_pos] != SENTINEL) last_pos--;
                    if(last_pos < 0) { // Completamente cheio
                        free(shuffled_arr); free(library); return NULL;
                    }
                    memmove(&library[last_pos + 1], &library[last_pos], (pos - last_pos) * sizeof(int));
                    library[pos] = elem;
                 } else {
                    memmove(&library[gap_finder], &library[gap_finder+1], (pos - gap_finder -1) * sizeof(int));
                    library[pos] = elem;
                 }

            } else {
                memmove(&library[pos + 1], &library[pos], (gap_finder - pos) * sizeof(int));
                library[pos] = elem;
            }
        }
        
        num_inserted++;
        if (num_inserted == round_goal && num_inserted < n) {
            // Rebalanceamento
            int* elements = (int*)malloc(num_inserted * sizeof(int));
            if (!elements) { free(shuffled_arr); free(library); return NULL; }
            int count = 0;
            for(size_t i=0; i < lib_size && count < num_inserted; ++i) {
                if(library[i] != SENTINEL) {
                    elements[count++] = library[i];
                }
            }

            for (size_t i = 0; i < lib_size; i++) library[i] = SENTINEL;

            int next_round_goal = num_inserted * 2 < n ? num_inserted * 2 : n;
            double target_space = ceil((1 + EPSILON) * next_round_goal);
            if (target_space > lib_size) target_space = lib_size;
            
            for(int i=0; i < num_inserted; ++i) {
                int new_pos = floor(i * target_space / num_inserted);
                if(new_pos >= lib_size) new_pos = lib_size - 1;
                // Procura um espaço vago a partir da posição calculada
                while(library[new_pos] != SENTINEL && new_pos < lib_size-1) new_pos++;
                library[new_pos] = elements[i];
            }
            
            free(elements);
            round_goal *= 2;
        }
    }

    // Cria o array final
    int* sorted_arr = (int*)malloc(n * sizeof(int));
    if (!sorted_arr) { free(shuffled_arr); free(library); return NULL; }
    int count = 0;
    for (size_t i = 0; i < lib_size && count < n; i++) {
        if (library[i] != SENTINEL) {
            sorted_arr[count++] = library[i];
        }
    }

    free(shuffled_arr);
    free(library);
    return sorted_arr;
}

void librarySortWrapper(int arr[], int n) {
    int* sorted_arr = librarySort(arr, n);
    if (sorted_arr) {
        memcpy(arr, sorted_arr, n * sizeof(int));
        free(sorted_arr);
    }
}

// --- Implementação Clássica do Merge Sort ---

/**
 * @brief Mescla duas sub-arrays de arr[].
 * A primeira sub-array é arr[l..m].
 * A segunda sub-array é arr[m+1..r].
 * Esta é a função "conquistar" do algoritmo.
 */
void merge_ms(int arr[], int l, int m, int r) {
    int i, j, k;
    int n1 = m - l + 1;
    int n2 = r - m;

    // Cria arrays temporários para armazenar as metades
    int* L = (int*)malloc(n1 * sizeof(int));
    int* R = (int*)malloc(n2 * sizeof(int));

    // Tratamento de erro de alocação
    if (L == NULL || R == NULL) {
        if (L) free(L);
        if (R) free(R);
        fprintf(stderr, "Falha na alocação de memória para o mergeSort\n");
        return;
    }

    // Copia os dados para os arrays temporários L[] e R[]
    for (i = 0; i < n1; i++)
        L[i] = arr[l + i];
    for (j = 0; j < n2; j++)
        R[j] = arr[m + 1 + j];

    // Mescla os arrays temporários de volta em arr[l..r], de forma ordenada
    i = 0; // Índice inicial da primeira sub-array
    j = 0; // Índice inicial da segunda sub-array
    k = l; // Índice inicial da sub-array mesclada
    while (i < n1 && j < n2) {
        if (L[i] <= R[j]) {
            arr[k] = L[i];
            i++;
        } else {
            arr[k] = R[j];
            j++;
        }
        k++;
    }

    // Copia os elementos restantes de L[], se houver algum
    while (i < n1) {
        arr[k] = L[i];
        i++;
        k++;
    }

    // Copia os elementos restantes de R[], se houver algum
    while (j < n2) {
        arr[k] = R[j];
        j++;
        k++;
    }

    // Libera a memória dos arrays temporários
    free(L);
    free(R);
}

/**
 * @brief Função recursiva principal que implementa o Merge Sort.
 * @param arr Array a ser ordenado.
 * @param l Índice da esquerda (início).
 * @param r Índice da direita (fim).
 */
void mergeSortRecursive(int arr[], int l, int r) {
    if (l < r) {
        // Encontra o ponto do meio para dividir o array em dois
        // Usar l + (r - l) / 2 evita overflow para l e r muito grandes
        int m = l + (r - l) / 2;

        // Chama a função recursivamente para as duas metades (dividir)
        mergeSortRecursive(arr, l, m);
        mergeSortRecursive(arr, m + 1, r);

        // Mescla as duas metades já ordenadas (conquistar)
        merge_ms(arr, l, m, r);
    }
}

/**
 * @brief Função principal (wrapper) para o Merge Sort.
 * Esta função é chamada pelo benchmark e prepara a chamada recursiva inicial.
 */
void mergeSort(int arr[], int n) {
    if (n > 1) { // Só precisa ordenar se houver mais de um elemento
        mergeSortRecursive(arr, 0, n - 1);
    }
}