#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <dirent.h> 
#include <sys/stat.h>

#include "algoritmos_ordenacao.h"

// --- Nova Função para Medir Pico de Memória (Apenas para Linux) ---
long get_peak_memory_kb() {
#ifdef __linux__
    FILE* f = fopen("/proc/self/status", "r");
    if (!f) {
        return 0;
    }
    char line[128];
    long vm_peak = 0;
    while (fgets(line, 128, f) != NULL) {
        if (strncmp(line, "VmPeak:", 7) == 0) {
            sscanf(line + 7, "%ld", &vm_peak);
            break;
        }
    }
    fclose(f);
    return vm_peak;
#else
    // Retorna 0 se não estiver em Linux, pois não temos um método portável
    return 0;
#endif
}


// Protótipos das novas funções
void executar_benchmark_para_arquivo(const char* caminho_completo, const char* nome_arquivo, const char* arquivo_resultados);
void percorrer_diretorios(const char* path_base, const char* arquivo_resultados);

// Função para carregar um único arquivo de teste
int* carregar_dados(const char* caminho, int* tamanho) {
    FILE* f = fopen(caminho, "r");
    if (!f) {
        perror("Erro ao abrir arquivo");
        return NULL;
    }

    // Conta o número de linhas/números para alocar memória
    int count = 0;
    int temp;
    while (fscanf(f, "%d", &temp) == 1) {
        count++;
    }

    if (count == 0) {
        fclose(f);
        *tamanho = 0;
        return NULL;
    }
    
    // Aloca memória e lê os dados
    int* dados = (int*)malloc(count * sizeof(int));
    if (!dados) {
        fclose(f);
        return NULL;
    }
    
    rewind(f); // Volta para o início do arquivo
    for (int i = 0; i < count; i++) {
        fscanf(f, "%d", &dados[i]);
    }

    fclose(f);
    *tamanho = count;
    return dados;
}

// Contém a lógica de benchmark para um único arquivo.
void executar_benchmark_para_arquivo(const char* caminho_completo, const char* nome_arquivo, const char* arquivo_resultados) {
    // Extrai tipo e tamanho do nome do arquivo
    char tipo_dado[100];
    int tamanho_dado;
    char nome_base[256];
    strncpy(nome_base, nome_arquivo, sizeof(nome_base) - 1);
    nome_base[sizeof(nome_base) - 1] = '\0';

    char *dot = strrchr(nome_base, '.');
    if (dot) *dot = '\0'; // Remove a extensão .txt

    char* last_underscore = strrchr(nome_base, '_');
    if (last_underscore) {
        tamanho_dado = atoi(last_underscore + 1);
        *last_underscore = '\0';
        strcpy(tipo_dado, nome_base);
    } else {
        return; // Formato de nome de arquivo inválido
    }
    
    printf("\n--- Processando conjunto: %s com %d itens de '%s' ---\n", tipo_dado, tamanho_dado, caminho_completo);
    
    // Carrega os dados originais
    int tamanho_real;
    int* dados_originais = carregar_dados(caminho_completo, &tamanho_real);
    if (!dados_originais || tamanho_real != tamanho_dado) {
        printf("Erro ao carregar ou tamanho inconsistente para %s\n", caminho_completo);
        if (dados_originais) free(dados_originais);
        return;
    }

    // Define os algoritmos a testar
    const char* nomes_algos[] = {"timsort", "bubbleSort", "selectionSort", "insertionSort", "librarySort", "mergeSort"};
    void (*funcoes_algos[])(int[], int) = {timsort, bubbleSort, selectionSort, insertionSort, librarySortWrapper, mergeSort};
    int num_algos = sizeof(nomes_algos) / sizeof(nomes_algos[0]);

    for (int i = 0; i < num_algos; i++) {

        if (tamanho_dado > 1000 && 
           (strcmp(nomes_algos[i], "bubbleSort") == 0 ||
            strcmp(nomes_algos[i], "selectionSort") == 0 ||
            strcmp(nomes_algos[i], "insertionSort") == 0) || strcmp(nomes_algos[i], "librarySort") == 0) {
            printf(" > Pulando '%s' (muito lento para este tamanho de entrada).\n", nomes_algos[i]);
            continue;
        }

        printf(" > Testando com '%s'...\n", nomes_algos[i]);

        // Cria uma cópia dos dados para cada ordenação
        int* dados_para_ordenar = (int*)malloc(tamanho_dado * sizeof(int));
        if (!dados_para_ordenar) continue;
        memcpy(dados_para_ordenar, dados_originais, tamanho_dado * sizeof(int));

        // Mede o tempo
        clock_t inicio = clock();
        funcoes_algos[i](dados_para_ordenar, tamanho_dado);
        clock_t fim = clock();
        double tempo_execucao_seg = ((double)(fim - inicio)) / CLOCKS_PER_SEC;
        
        // Mede o pico de memória
        long pico_memoria_kb = get_peak_memory_kb();

        // Libera a cópia
        free(dados_para_ordenar);

        // Grava o resultado
        FILE* f_res = fopen(arquivo_resultados, "a");
        if (f_res) {             
             fprintf(f_res, "%s,%s,%d,%.6f,%ld\n",                     
                     nomes_algos[i],
                     tipo_dado,
                     tamanho_dado,
                     tempo_execucao_seg,
                     pico_memoria_kb);
             fclose(f_res);
        }
         printf(" - Tempo: %.4f s | Pico Mem.: %ld KB\n", tempo_execucao_seg, pico_memoria_kb);
    }

    // Libera os dados originais do conjunto de teste
    free(dados_originais);
}


// Percorre recursivamente os diretórios em busca de arquivos .txt para benchmark
void percorrer_diretorios(const char* path_base, const char* arquivo_resultados) {
    DIR* d = opendir(path_base);
    if (!d) {
        // Não é um erro fatal, pode ser um arquivo
        return;
    }
    
    struct dirent* dir;
    while ((dir = readdir(d)) != NULL) {
        if (strcmp(dir->d_name, ".") == 0 || strcmp(dir->d_name, "..") == 0) {
            continue;
        }

        char caminho_completo[1024];
        snprintf(caminho_completo, sizeof(caminho_completo), "%s/%s", path_base, dir->d_name);
        
        struct stat path_stat;
        if (stat(caminho_completo, &path_stat) != 0) {
            perror("stat");
            continue;
        }

        if (S_ISDIR(path_stat.st_mode)) {
            percorrer_diretorios(caminho_completo, arquivo_resultados);
        } else if (S_ISREG(path_stat.st_mode) && strstr(dir->d_name, ".txt") != NULL) {
            executar_benchmark_para_arquivo(caminho_completo, dir->d_name, arquivo_resultados);
        }
    }
    closedir(d);
}


int main() {
    const char* arquivo_resultados = "comparativo_final_C_merge_tim_lib.csv";
    const char* diretorio_dados = "conjuntos_de_teste"; // Mude se necessário

    // Escreve o cabeçalho no arquivo de resultados
    FILE* f_res = fopen(arquivo_resultados, "w");
    if (!f_res) {
        perror("Não foi possível criar o arquivo de resultados");
        return 1;
    }
    fprintf(f_res, "data_hora,algoritmo,tipo_dado,tamanho_dado,tempo_s,pico_memoria_kb\n");
    fclose(f_res);

    printf("Iniciando benchmark em C...\n");

    percorrer_diretorios(diretorio_dados, arquivo_resultados);
    
    printf("\nBenchmark concluído! Resultados salvos em '%s'.\n", arquivo_resultados);

    return 0;
}

