/* v27: the highest bit encodes inhibition; source indices need <20 bits.
 * One packed 32-bit edge; prior round is immutable. */
#include <stdint.h>
#if defined(_WIN32)
#define API __declspec(dllexport)
#else
#define API __attribute__((visibility("default")))
#endif
static inline unsigned nivel(const uint8_t *x, uint32_t i) {
    return (x[i>>2] >> ((i&3)*2)) & 3u;
}
API void rodada270(uint32_t n, const uint32_t *offset,
                   const uint32_t *arestas,
                   const uint8_t *x, uint8_t *y, int threads) {
    uint32_t bytes=(n+3u)/4u;
    #pragma omp parallel for schedule(static) num_threads(threads) if(threads>1)
    for(uint32_t b=0;b<bytes;b++){
        uint8_t v=0;
        for(uint32_t i=4*b;i<n && i<4*b+4;i++){
            int64_t s=(int)nivel(x,i)-1;
            for(uint32_t k=offset[i];k<offset[i+1];k++) {
                uint32_t a=arestas[k];
                int sinal=1-2*(int)(a>>31);
                s+=sinal*(int)nivel(x,a & UINT32_C(0x7fffffff));
            }
            unsigned a=s<0?0:s>3?3:(unsigned)s;
            v |= (uint8_t)(a << (2*(i&3)));
        }
        y[b]=v;
    }
}
