#include <stdint.h>
#include <string.h>
// Quatro palavras de 64 bits por linha, ordem little-endian.
// Dois conjuntos de bits codificam os níveis 0..3.
typedef uint64_t par __attribute__((vector_size(16)));
static inline par contar(par x) {
    x -= (x>>1) & UINT64_C(0x5555555555555555);
    x = (x & UINT64_C(0x3333333333333333)) + ((x>>2)&UINT64_C(0x3333333333333333));
    x = (x+(x>>4))&UINT64_C(0x0f0f0f0f0f0f0f0f);
    x += x>>8; x += x>>16; x += x>>32;
    return x & 127;
}
int rodada(int n, const unsigned char *dados, const unsigned char *x, unsigned char *y, int vetor) {
    if(n<1 || n>256 || !dados || !x || !y) return -1;
    uint64_t planos[2][4]={{0}};
    for(int i=0;i<n;i++){
        if(x[i]>3) return -2;
        for(int j=0;j<2;j++) planos[j][i/64] |= (uint64_t)((x[i]>>j)&1)<<(i%64);
    }
    int largura=(n+63)/64;
    for(int i=0;i<n;i++){
        int v=x[i]-1;
        for(int k=0;k<2;k++){
            int soma=0;
            const unsigned char *p=dados+(2*i+k)*largura*8;
            int j=0;
            if(vetor) for(;j+1<largura;j+=2){
                par m,a,b;
                memcpy(&m,p+8*j,16);
                memcpy(&a,&planos[0][j],16);
                memcpy(&b,&planos[1][j],16);
                par t=contar(a&m)+(contar(b&m)<<1);
                soma+=(int)(t[0]+t[1]);
            }
            for(;j<largura;j++){
                uint64_t m;
                memcpy(&m,p+8*j,8);
                soma+=__builtin_popcountll(m & planos[0][j])+2*__builtin_popcountll(m & planos[1][j]);
            }
            v+=k?-soma:soma;
        }
        y[i]=v<0?0:v>3?3:v;
    }
    return 0;
}
