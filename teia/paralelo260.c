/* Packed 2-bit node activations, sparse signed incoming edges.
 * Each parallel worker owns a complete destination byte; it reads only
 * immutable prior-round state. No atomics, no race between neighboring nodes.
 * Called ONLY through the validated Python wrapper. */
#include <stdint.h>
#if defined(_WIN32)
#define API __declspec(dllexport)
#else
#define API __attribute__((visibility("default")))
#endif
static inline unsigned nivel(const uint8_t *x, uint32_t i) {
    return (x[i>>2] >> ((i&3)*2)) & 3u;
}
API void rodada260(uint32_t n, const uint32_t *offset,
                   const uint32_t *origem, const int8_t *peso,
                   const uint8_t *x, uint8_t *y, int threads) {
    uint32_t bytes=(n+3u)/4u;
    #pragma omp parallel for schedule(static) num_threads(threads) if(threads>1)
    for(uint32_t b=0;b<bytes;b++){
        uint8_t v=0;
        for(uint32_t i=4*b;i<n && i<4*b+4;i++){
            int64_t s=(int)nivel(x,i)-1;
            for(uint32_t k=offset[i];k<offset[i+1];k++)
                s += (int)peso[k] * (int)nivel(x,origem[k]);
            unsigned a=s<0?0:s>3?3:(unsigned)s;
            v |= (uint8_t)(a << (2*(i&3)));
        }
        y[b]=v;
    }
}
