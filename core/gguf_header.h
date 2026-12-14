#ifndef MINI_GGUF_H
#define MINI_GGUF_H
#include <stdint.h>
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
int mini_gguf_version(const unsigned char *b, size_t n, uint32_t *version);
#ifdef __cplusplus
}
#endif
#endif
