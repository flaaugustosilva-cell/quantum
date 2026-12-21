/* Diagnose the OpenMP runtime used by the native build. */
#include <omp.h>
#include <stdio.h>

int main(void) {
    const int pedidos[] = {1, 4};
    for (int i = 0; i < 2; ++i) {
        int equipe = 0;
        int iteracoes[4] = {0};
        int n = pedidos[i];
        #pragma omp parallel num_threads(n) if(n > 1) shared(equipe, iteracoes)
        {
            int id = omp_get_thread_num();
            #pragma omp single
            equipe = omp_get_num_threads();
            #pragma omp for schedule(static)
            for (int j = 0; j < 8192; ++j) {
                iteracoes[id]++;
            }
        }
        printf("%d %d %d %d %d %d\n", n, equipe,
               iteracoes[0], iteracoes[1], iteracoes[2], iteracoes[3]);
    }
    return 0;
}
