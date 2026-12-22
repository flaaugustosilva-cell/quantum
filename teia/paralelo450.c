/* Shared, read-only bitsets. One worker owns each rule/target output. */
#include <stdint.h>
#if defined(_WIN32)
#define API __declspec(dllexport)
#else
#define API __attribute__((visibility("default")))
#endif
API void contar450(uint32_t np,uint32_t nt,uint32_t nr,uint32_t w,
    const uint64_t *perfis,const uint64_t *resultados,const uint32_t *regras,
    uint32_t *saida,int threads) {
    #pragma omp parallel for schedule(static) num_threads(threads) if(threads>1)
    for(uint32_t tarefa=0;tarefa<nt*nr;tarefa++){
        uint32_t t=tarefa/nr,r=tarefa%nr;
        uint32_t a=regras[2*r],b=regras[2*r+1];
        uint32_t total=0,p=0,n=0,c=0;
        for(uint32_t k=0;k<w;k++){
            uint64_t m=perfis[a*w+k];
            if(b<np)m &= perfis[b*w+k];
            total+=__builtin_popcountll(m);
            p+=__builtin_popcountll(m & resultados[(3*t)*w+k]);
            n+=__builtin_popcountll(m & resultados[(3*t+1)*w+k]);
            c+=__builtin_popcountll(m & resultados[(3*t+2)*w+k]);
        }
        saida[4*tarefa]=total;saida[4*tarefa+1]=p;
        saida[4*tarefa+2]=n;saida[4*tarefa+3]=c;
    }
}
