/* Remix: textos e graficos em portugues, lidos do cartao no lugar de arquivos da ROM.
 * Vem de tools/localize_portuguese.py --gerar (a/0/2/7) e tools/graficos_portugues.py (a/0/6/8, Pokedex); as
 * imagens com palavras, de varios arquivos, vem juntas de tools/imagens_portugues.py. Entram como se
 * estivessem depois do fim da ROM: a entrada de cada um na tabela de arquivos passa a apontar para la, e o cache da ROM
 * serve tudo do mesmo jeito. Sem o arquivo, ou se ele nao servir, o jogo usa o da ROM. */
#define REMIX_ARQS 3
static struct { const char *caminho; u32 n, base, size; } rt[REMIX_ARQS] = {   /* n: arquivos dentro do NARC no SoulSilver (US) */
    { "sdmc:/3ds/soulsilver3ds/textos_pt.narc", 829u, 0, 0 },
    { "sdmc:/3ds/soulsilver3ds/zukan_pt.narc", 123u, 0, 0 },
    { "sdmc:/3ds/soulsilver3ds/imagens_pt.bin", 0, 0, 0 },   /* n: sem uso, ver P3DS_RemixImagens */
};
static u32 rtRom, rtFim;    /* tamanho real da ROM; fim do ultimo arquivo do cartao (0 = nenhum) */

/* qual: 0 textos, 1 Pokedex. ent: a entrada do arquivo na tabela. Devolve o tamanho que a ROM passa a ter. (thread do jogo) */
u32 P3DS_RemixArquivo(int qual, unsigned char *ent, u32 romSize) {
    const char *nome = strrchr(rt[qual].caminho, '/') + 1;
    FILE *f = fopen(rt[qual].caminho, "rb");
    if (!f) { PSPNativeMemLog("[TEXTOS] sem %s: usa a ROM", nome); return romSize; }
    u32 h[7]; long n = -1;
    const int ok = fread(h, 4, 7, f) == 7 && !memcmp(h, "NARC", 4) && !memcmp(&h[4], "BTAF", 4) && (h[6] & 0xFFFF) == rt[qual].n
                && !fseek(f, 0, SEEK_END) && (n = ftell(f)) > 0 && (u32)n == h[2] && (u32)n < 0x2000000u;
    fclose(f);
    if (!ok) { PSPNativeMemLog("[TEXTOS] %s invalido (%ld bytes): usa a ROM", nome, n); return romSize; }
    if (!rtFim) rtRom = romSize;
    rt[qual].base = (romSize + BLK - 1) / BLK * BLK; rt[qual].size = (u32)n; rtFim = rt[qual].base + rt[qual].size;
    const u32 v[2] = { rt[qual].base, rtFim }; memcpy(ent, v, 8);
    PSPNativeMemLog("[TEXTOS] %s em uso (%lu bytes)", nome, (unsigned long)n);
    return rtFim;
}

/* Imagens com palavras: 'RMXI', quantidade e, por arquivo, numero na ROM, tamanho na ROM, inicio e tamanho no pacote.
 * O tamanho na ROM precisa bater em todos, senao nada muda. fat/nFat: a tabela de arquivos e quantas entradas ela tem. */
u32 P3DS_RemixImagens(unsigned char *fat, u32 nFat, u32 romSize) {
    FILE *f = fopen(rt[2].caminho, "rb");
    if (!f) { PSPNativeMemLog("[TEXTOS] sem imagens_pt.bin: usa a ROM"); return romSize; }
    u32 h[2] = { 0, 0 }, v[64][4], e[2]; long n = -1;
    int ok = fread(h, 4, 2, f) == 2 && !memcmp(h, "RMXI", 4) && h[1] && h[1] <= 64 && fread(v, 16, h[1], f) == h[1]
          && !fseek(f, 0, SEEK_END) && (n = ftell(f)) > 0 && (u32)n < 0x2000000u;
    fclose(f);
    for (u32 i = 0; ok && i < h[1]; i++) {
        ok = v[i][0] < nFat && v[i][2] <= (u32)n && v[i][3] <= (u32)n - v[i][2];
        if (ok) { memcpy(e, fat + v[i][0] * 8, 8); ok = e[1] - e[0] == v[i][1]; }
    }
    if (!ok) { PSPNativeMemLog("[TEXTOS] imagens_pt.bin invalido (%ld bytes): usa a ROM", n); return romSize; }
    if (!rtFim) rtRom = romSize;
    rt[2].base = (romSize + BLK - 1) / BLK * BLK; rt[2].size = (u32)n; rtFim = rt[2].base + rt[2].size;
    for (u32 i = 0; i < h[1]; i++) {
        e[0] = rt[2].base + v[i][2]; e[1] = e[0] + v[i][3]; memcpy(fat + v[i][0] * 8, e, 8);
    }
    PSPNativeMemLog("[TEXTOS] imagens_pt.bin em uso (%lu arquivos)", (unsigned long)h[1]);
    return rtFim;
}

/* 1 = os textos em portugues estao em uso (a Pokedex passa a mostrar metros e quilos). */
int P3DS_RemixPortugues(void) { return rt[0].size != 0; }

/* Le [off, off+len) da ROM seguida dos arquivos do cartao. pt: os arquivos desta thread. 1 = leu tudo. */
static int remixLer(FILE *fp, FILE **pt, u32 off, void *dst, u32 len) {
    u8 *d = dst; u32 n = len;
    if (!rtFim || off < rtRom) {
        if (rtFim && n > rtRom - off) n = rtRom - off;
        clearerr(fp);
        if (fseek(fp, (long)off, SEEK_SET) || fread(d, 1, n, fp) != n) { clearerr(fp); return 0; }
        d += n; off += n; len -= n;
    }
    for (int k = 0; len && k < REMIX_ARQS; k++) {
        const u32 ini = rt[k].base, fim = ini + rt[k].size;
        if (!rt[k].size || off >= fim) continue;
        if (off < ini) { n = ini - off; if (n > len) n = len; memset(d, 0, n); d += n; off += n; len -= n; }
        n = fim - off; if (n > len) n = len;
        int ok = !n;
        for (int vez = 0; !ok && vez < 2; vez++) {      /* depois de dormir o arquivo precisa ser reaberto */
            if (!pt[k]) pt[k] = fopen(rt[k].caminho, "rb");
            if (!pt[k]) return 0;
            ok = !fseek(pt[k], (long)(off - ini), SEEK_SET) && fread(d, 1, n, pt[k]) == n;
            if (!ok) { fclose(pt[k]); pt[k] = NULL; }
        }
        if (!ok) return 0;
        d += n; off += n; len -= n;
    }
    return !len;
}
