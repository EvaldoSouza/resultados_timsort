#ifndef ALGORITMOS_ORDENACAO_H
#define ALGORITMOS_ORDENACAO_H

// --- Declarações das Funções de Ordenação ---

// Timsort
void timsort(int arr[], int n);

// Bubble Sort
void bubbleSort(int arr[], int n);

// Selection Sort
void selectionSort(int arr[], int n);

// Insertion Sort (padrão)
void insertionSort(int arr[], int n);

// Library Sort (Insertion Sort Otimizado)
// Retorna um novo array alocado dinamicamente. O chamador DEVE liberar a memória com free().
// Se a ordenação falhar (ex: falha de alocação), retorna NULL.
int* librarySort(const int arr[], int n);

// Função wrapper para o Library Sort que modifica o array original
void librarySortWrapper(int arr[], int n);

//merge sort, tambem sendo comparado por ter sido usado no timsort
void mergeSort(int arr[], int n);

#endif // ALGORITMOS_ORDENACAO_H