// Confere RemixTitle2D contra a rotina do port, pixel por pixel, com telas sorteadas.
//   g++ -O2 -I PASTA_DA_PLATAFORMA teste_titulo.cpp -o teste && ./teste
#include <chrono>
#include <cstdio>
#include <random>
#include <vector>
#include "title_layers.h"
#include "remix_titulo.h"
int main() {
    std::mt19937 g(1);
    std::vector<uint8_t> bg(0x20000);
    std::vector<uint32_t> a(320 * 192), b(320 * 192);
    double ta = 0, tb = 0;
    unsigned aceitas = 0, efeitos[4] = {};
    uint8_t r[0x70] = {};
    uint16_t pal[256];
    int wide = 0;
    for (int t = 0; t < 3000; t++) {
        auto w = [&](unsigned o, unsigned v) { r[o] = v; r[o + 1] = v >> 8; };
        if (t % 6 == 0) { // tela nova
            for (auto &p : pal) p = g();
            if (t % 60 == 0) // blocos: vazios, cheios e aleatorios
                for (unsigned i = 0; i < 0x20000; i += 32) { const unsigned k = g() % 3; for (unsigned j = 0; j < 32; j++) bg[i + j] = k == 0 ? 0 : k == 1 ? (g() % 3 ? 0 : g()) : g(); }
            w(0, (g() & 0xF00) | (t % 97 == 0 ? g() & 0xF087 : 0)); w(2, t % 101 == 0 ? g() : 1);
            for (int i = 0; i < 4; i++) { w(8 + i * 2, g()); w(0x10 + i * 4, g()); w(0x12 + i * 4, g()); }
            w(0x4C, g() % 4 ? 0 : g()); w(0x50, g()); w(0x54, g()); w(0x6C, g() % 2 ? 0 : g());
            wide = g() & 1;
        } else switch (g() % 8) { // a mesma tela com uma mudanca pequena
            case 0: pal[g() % 256] = g(); break;
            case 1: bg[g() % 0x20000] = g(); break;
            case 2: w(0x10 + (g() % 8) * 2, g()); break;
            case 3: w(0x50, g()); break;
            case 4: w(0x6C, g()); break;
            case 5: w(0x54, g()); break;
            case 6: w(0x4C, g()); break;
            default: break;
        }
        w(0x52, g());
        if (t % 500 == 499) RemixTitleFree(); // sair do titulo e voltar
        std::fill(a.begin(), a.end(), 0);
        auto t0 = std::chrono::steady_clock::now();
        int ra = SS3DS_Title2D(r, bg.data(), pal, a.data(), wide);
        auto t1 = std::chrono::steady_clock::now();
        int rb = RemixTitle2D(r, bg.data(), pal, b.data(), wide);
        auto t2 = std::chrono::steady_clock::now();
        ta += std::chrono::duration<double>(t1 - t0).count(); tb += std::chrono::duration<double>(t2 - t1).count();
        if (ra != rb || (ra && memcmp(a.data(), b.data(), (wide ? 320 : 256) * 192 * 4))) { printf("DIFERENTE no caso %d (largo %d, retorno %d/%d)\n", t, wide, ra, rb); return 1; }
        aceitas += ra; efeitos[(r[0x50] >> 6) & 3] += ra;
    }
    RemixTitleFree();
    printf("3000 telas iguais, %u desenhadas, %u com camadas reaproveitadas (efeitos %u %u %u %u); tempo antigo/novo = %.1f\n", aceitas, remixTitlePart, efeitos[0], efeitos[1], efeitos[2], efeitos[3], ta / tb);
}
