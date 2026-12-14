#include "gguf_header.h"
#include <array>
#include <fstream>
#include <filesystem>
#include <iostream>
#ifdef _WIN32
int wmain(int argc,wchar_t** argv){
#else
int main(int argc,char** argv){
#endif
 if(argc!=2){std::cerr<<"Usage: gguf-inspect MODEL.gguf\n";return 2;}
 std::ifstream f(std::filesystem::path(argv[1]),std::ios::binary);
 std::array<unsigned char,24> b{};uint32_t v=0;
 if(!f.read(reinterpret_cast<char*>(b.data()),b.size())||!mini_gguf_version(b.data(),b.size(),&v)){std::cerr<<"Invalid GGUF header\n";return 1;}
 std::cout<<"GGUF version "<<v<<" (header only, not integrity certification)\n";return 0;
}
