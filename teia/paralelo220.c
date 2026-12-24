/* Synthetic synchronous sparse propagation: immutable input, independent outputs. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <omp.h>
#define N 1000000
#define R 100
static void rodada(const uint8_t *a,uint8_t *b,int threads){
#pragma omp parallel for num_threads(threads) schedule(static)
 for(int i=0;i<N;i++) {unsigned v=a[i]+a[(i+1)%N]+a[(i+17)%N]; b[i]=(uint8_t)(v>=2);}
}
int main(void){uint8_t *a=malloc(N),*b=malloc(N),*ref=malloc(N);if(!a||!b||!ref)return 2;for(int i=0;i<N;i++)a[i]=(i%7==0||i%11==0);rodada(a,ref,1);for(int t=1;t<=4;t*=2){rodada(a,b,t);if(memcmp(b,ref,N))return 3;double s=omp_get_wtime();for(int j=0;j<R;j++)rodada(a,b,t);printf("threads=%d ms/rodada=%.4f\n",t,(omp_get_wtime()-s)*1000/R);}free(a);free(b);free(ref);return 0;}
