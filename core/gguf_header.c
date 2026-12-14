#include "gguf_header.h"
#include <string.h>
int mini_gguf_version(const unsigned char *b, size_t n, uint32_t *v) {
    if (!b || !v || n < 24 || memcmp(b,"GGUF",4)) return 0;
    uint32_t x=(uint32_t)b[4]|((uint32_t)b[5]<<8)|((uint32_t)b[6]<<16)|((uint32_t)b[7]<<24);
    if(x!=2 && x!=3) return 0;
    *v=x;return 1;
}
