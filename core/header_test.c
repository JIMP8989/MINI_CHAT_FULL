#include "gguf_header.h"
int main(void){unsigned char b[24]={'G','G','U','F',3};uint32_t v=0;if(!mini_gguf_version(b,24,&v)||v!=3)return 1;if(mini_gguf_version(b,7,&v))return 2;b[4]=9;if(mini_gguf_version(b,24,&v))return 3;return 0;}
