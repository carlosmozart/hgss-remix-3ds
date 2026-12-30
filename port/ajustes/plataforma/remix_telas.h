/* HGSS Remix: telas no jeito do emerald3ds. Incluir em render3ds.cpp depois de ss3ds_catchui.h e das etiquetas de golpe.
   O jogo so anota os dados (gancho 9571); aqui fica o desenho e o toque da lista. */
#pragma once
extern "C" {
extern volatile int P3DS_RemixEfeito[16], P3DS_RemixMenu[8], P3DS_RemixLista[8], P3DS_RemixRepel; extern int P3DS_RemixCartao, P3DS_RemixFoto;
extern char P3DS_RemixBolaNome[32], P3DS_RemixListaNome[4][32];
}

/* --- Cartao do menu inicial: o fundo que anda (BG1 do motor B, texto de 256x256) segue nas laterais da tela larga --- */
#define rtLado P3DS_WideFillBuf /* o mesmo buffer das outras telas largas: nao ha 48 KB de folga na memoria fixa */
static bool rtCartaoLados() {
    const u8 *R = (const u8 *)PSPNative_GfxRegisters + 0x1000;
    const unsigned dc = R[0] | R[1] << 8 | R[2] << 16 | (unsigned)R[3] << 24, cnt = R[0xA] | R[0xB] << 8;
    if (!P3DS_RemixCartao || P3DS_InTitle || P3DS_InField || P3DS_InBattle || (dc & 7) != 5 || !(dc & 0x200) || !P3DS_CfgInt("wide_menus", 1)) return false;
    const unsigned letras = (cnt >> 2 & 15) * 0x4000, mapa = (cnt >> 8 & 31) * 0x800, hx = (R[0x14] | R[0x15] << 8) & 255, vy = (R[0x16] | R[0x17] << 8) & 255;
    const u16 *pal = (const u16 *)(GPU::Palette + 1024); const u8 *v = GPU::VRAMFlat_BBG;
    const unsigned mb = R[0x6C] | R[0x6D] << 8, modo = mb >> 14; int f = mb & 31; if (f > 16) f = 16;
    u32 cor[256];
    for (int i = 0; i < 256; i++) { const u16 c = pal[i & 15 ? i : 0]; int k[3] = { (c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3 };
        for (int &x : k) { x |= x >> 5; if (modo == 1) x += (255 - x) * f / 16; else if (modo == 2) x -= x * f / 16; }
        cor[i] = (u32)k[0] << 24 | (u32)k[1] << 16 | (u32)k[2] << 8 | 255; }
    for (unsigned y = 0; y < 192; y++) for (unsigned x = 0; x < 64; x++) {
        const unsigned sx = ((x < 32 ? x - 32 : x + 224) + hx) & 255, sy = (y + vy) & 255, a = (mapa + (sy >> 3) * 64 + (sx >> 3) * 2) & 0x1FFFF;
        const unsigned e = v[a] | v[a + 1] << 8, px = e & 0x400 ? 7 - (sx & 7) : sx & 7, py = e & 0x800 ? 7 - (sy & 7) : sy & 7;
        const unsigned b = v[(letras + (e & 0x3FF) * 32 + py * 4 + px / 2) & 0x1FFFF] >> (px & 1) * 4 & 15;
        rtLado[y * 64 + x] = cor[b ? (e >> 12) * 16 + b : 0]; }
    return true;
}

/* --- foto do cartao (SELECT no menu inicial): PNG de 256x192, sem compressao, em cartoes/cartao_NNN.png --- */
static u32 rtCrc(u32 c, const u8 *p, size_t n) {
    while (n--) { c ^= *p++; for (int k = 0; k < 8; k++) c = c >> 1 ^ (c & 1 ? 0xEDB88320u : 0); }
    return c; }
static void rtBE(u8 *p, u32 v) { p[0] = (u8)(v >> 24); p[1] = (u8)(v >> 16); p[2] = (u8)(v >> 8); p[3] = (u8)v; }
static bool rtParte(FILE *f, const char *tipo, const u8 *dados, size_t n) {
    u8 a[8], b[4]; rtBE(a, (u32)n); memcpy(a + 4, tipo, 4); rtBE(b, ~rtCrc(rtCrc(~0u, a + 4, 4), dados, n));
    return fwrite(a, 1, 8, f) == 8 && (!n || fwrite(dados, 1, n, f) == n) && fwrite(b, 1, 4, f) == 4; }
static void rtFoto(const u32 *img) {
    enum { LINHA = 1 + 256 * 3, BRUTO = LINHA * 192, BLOCO = 65535, BLOCOS = (BRUTO + BLOCO - 1) / BLOCO, TOTAL = 2 + BLOCOS * 5 + BRUTO + 4 };
    char nome[80], aviso[80]; int num = 1; bool ok = false;
    mkdir("sdmc:/3ds/soulsilver3ds/cartoes", 0777);
    for (; num < 1000; num++) { snprintf(nome, sizeof nome, "sdmc:/3ds/soulsilver3ds/cartoes/cartao_%03d.png", num);
        FILE *e = fopen(nome, "rb"); if (!e) break; fclose(e); }
    u8 *z = num < 1000 ? (u8 *)malloc(TOTAL) : NULL;
    if (z) { u32 a = 1, b = 0; size_t p = 0; z[p++] = 0x78; z[p++] = 0x01;
        for (int i = 0; i < BRUTO; i++) {
            if (i % BLOCO == 0) { const unsigned n = BRUTO - i < BLOCO ? BRUTO - i : BLOCO; z[p++] = i + (int)n == BRUTO; z[p++] = n & 255; z[p++] = n >> 8; z[p++] = ~n & 255; z[p++] = ~n >> 8 & 255; }
            const int x = i % LINHA; const u8 v = x ? (u8)(img[i / LINHA * 256 + (x - 1) / 3] >> (x - 1) % 3 * 8) : 0;
            z[p++] = v; a += v; if (a >= 65521) a -= 65521; b += a; if (b >= 65521) b -= 65521; }
        rtBE(z + p, b << 16 | a); p += 4;
        FILE *f = fopen(nome, "wb");
        if (f) { static const u8 ini[8] = { 0x89, 'P', 'N', 'G', 13, 10, 26, 10 }, cab[13] = { 0, 0, 1, 0, 0, 0, 0, 192, 8, 2, 0, 0, 0 };
            ok = fwrite(ini, 1, 8, f) == 8 && rtParte(f, "IHDR", cab, 13) && rtParte(f, "IDAT", z, p) && rtParte(f, "IEND", z, 0);
            if (fclose(f)) ok = false; if (!ok) remove(nome); }
        free(z); }
    if (ok) snprintf(aviso, sizeof aviso, "Foto salva: cartao_%03d.png", num);
    else snprintf(aviso, sizeof aviso, "Falha ao salvar a foto");
    PSPNativeMemLog("[REMIX] foto do cartao: %s %s", nome, ok ? "ok" : "FALHOU"); P3DS_Toast(aviso); }

/* --- batalha: botao da Ultima Bola e resumo do campo no menu de acao --- */
static u32 rtCorBola(int item) {
    switch (item) { case 1: return SUI_RGB(150, 60, 190); case 2: return SUI_RGB(70, 70, 80); case 3: return SUI_RGB(50, 110, 220); case 4: return SUI_RGB(226, 56, 56);
        case 5: return SUI_RGB(110, 150, 70); case 6: return SUI_RGB(40, 160, 170); case 7: return SUI_RGB(50, 130, 210); case 8: return SUI_RGB(60, 170, 90); case 9: return SUI_RGB(220, 90, 50);
        case 10: return SUI_RGB(200, 160, 60); case 11: return SUI_RGB(210, 70, 60); case 12: return SUI_RGB(200, 60, 60); case 13: return SUI_RGB(40, 90, 70); case 14: return SUI_RGB(240, 130, 190);
        case 15: return SUI_RGB(70, 160, 230); case 16: return SUI_RGB(190, 40, 60); default: return SUI_RGB(200, 120, 60); } }
static void rtBola(u32 *b, int cx, int cy, u32 cor) {
    for (int y = -6; y <= 6; y++) for (int x = -6; x <= 6; x++) { const int d = x * x + y * y; if (d > 38) continue;
        u32 c = d > 27 ? SUI_RGB(24, 16, 24) : y < 0 ? cor : y > 0 ? SUI_RGB(248, 248, 252) : SUI_RGB(24, 16, 24);
        if (d < 7) c = d < 3 ? SUI_RGB(255, 255, 255) : SUI_RGB(24, 16, 24); suiPx(b, cx + x, cy + y, c); } }
/* etiquetas em fila; dir: da direita para a esquerda. Devolve onde parou, ou -1 se nao coube */
static int rtFicha(u32 *img, const SUiText &T, int x, int lim, int y, bool dir, const char *t, u32 cor) {
    const int w = suiSWidth(T, t) + 9, x0 = dir ? x - w : x; if (dir ? x0 < lim : x0 + w > lim) return -1;
    cc::rrect(img, x0, y, x0 + w, y + 13, 6, cc::mixc(cor, SUI_RGB(255, 255, 255), 60), cc::mixc(cor, SUI_RGB(0, 0, 0), 60));
    suiSDraw(T, img, x0 + 5, y, t, SUI_RGB(255, 255, 255), cc::mixc(cor, SUI_RGB(0, 0, 0), 150)); return dir ? x0 - 2 : x0 + w + 2; }
static void rtCampo(u32 *img, const SUiText &T) {
    static const char *const clima[6] = { "", "Chuva", "Areia", "Sol", "Granizo", "Neblina" };
    static const u32 corClima[6] = { 0, SUI_RGB(56, 110, 200), SUI_RGB(170, 130, 60), SUI_RGB(214, 120, 30), SUI_RGB(70, 150, 180), SUI_RGB(110, 116, 132) };
    static const char *const atr[7] = { "Atq", "Def", "Vel", "AtE", "DfE", "Pre", "Eva" };
    static const char *const lado[8] = { "Refl.", "T. Luz", "Salvag.", "Neblina", "V. Cauda", "Espinhos", "Esp. T\363x.", "Pedras" };
    static const u8 ordem[7] = { 0, 1, 3, 4, 2, 5, 6 };
    int p[48]; for (int i = 0; i < 48; i++) p[i] = P3DS_CampoInfo[i]; if (!p[0]) return;
    char t[24]; int x = 4;
    if (p[1] > 0 && p[1] < 6) { if (p[2] > 0) snprintf(t, sizeof t, "%s %d", clima[p[1]], p[2]); else snprintf(t, sizeof t, "%s", clima[p[1]]); x = rtFicha(img, T, x, 126, 21, false, t, corClima[p[1]]); }
    if (p[4] && x > 0) { snprintf(t, sizeof t, "Truque %d", p[4]); x = rtFicha(img, T, x, 126, 21, false, t, SUI_RGB(170, 70, 170)); }
    if (p[3] && x > 0) { snprintf(t, sizeof t, "Grav. %d", p[3]); rtFicha(img, T, x, 126, 21, false, t, SUI_RGB(100, 80, 180)); }
    for (int q = 0; q < 2; q++) { x = q ? 252 : 4; const int lim = 128; /* o seu lado a esquerda, o do inimigo a direita */
        for (int s = 0; s < 2 && x > 0; s++) { const int b = q + 2 * s; if (!p[28 + b]) continue;
            for (int k = 0; k < 7 && x > 0; k++) { const int v = ((p[24 + b] >> 4 * ordem[k]) & 15) - 6; if (!v) continue;
                snprintf(t, sizeof t, "%s%+d", atr[ordem[k]], v); x = rtFicha(img, T, x, lim, 129, q, t, v > 0 ? SUI_RGB(40, 150, 80) : SUI_RGB(196, 70, 56)); } }
        for (int k = 0; k < 8 && x > 0; k++) if (p[8 + 8 * q + k]) { if (k == 7) snprintf(t, sizeof t, "%s", lado[k]); else snprintf(t, sizeof t, "%s %d", lado[k], p[8 + 8 * q + k]);
            x = rtFicha(img, T, x, lim, 129, q, t, k < 5 ? SUI_RGB(50, 110, 190) : SUI_RGB(120, 90, 60)); } } }
static void drawMenuBatalha(u32 *img) {
    static bool antes; static int ult; const int falta = P3DS_RemixMenu[0]; if (falta > 0) P3DS_RemixMenu[0] = falta - 1;
    const int bola = P3DS_RemixMenu[1]; const bool campo = P3DS_CfgInt("battle_field", 0), ve = falta > 0 && P3DS_InBattle && !cy.open && (bola || campo);
    const int marca = ve ? 1 + bola * 1000 + P3DS_RemixMenu[2] : 0;
    if (ve != antes || marca != ult) { antes = ve; ult = marca; BLINV; } if (!ve) return;
    const bool nitido = hintSharpBegin(img); const SUiText &T = nitido ? kSuiText : kRtJogo;
    if (campo) rtCampo(img, T);
    if (bola) { char q[12]; snprintf(q, sizeof q, "x%d", P3DS_RemixMenu[2]); const u32 cor = SUI_RGB(44, 62, 104);
        cc::rrect(img, 130, 21, 253, 38, 7, SUI_RGB(8, 14, 30), SUI_RGB(8, 14, 30), 150); cc::rrect(img, 129, 19, 252, 36, 7, SUI_RGB(214, 226, 250), SUI_RGB(150, 170, 214));
        cc::rrect(img, 130, 20, 251, 35, 6, cc::mixc(cor, SUI_RGB(255, 255, 255), 50), cor); rtBola(img, 140, 27, rtCorBola(bola));
        suiSDraw(T, img, 150, 21, P3DS_RemixBolaNome, SUI_RGB(255, 255, 255), SUI_RGB(12, 20, 44)); suiSDraw(T, img, 246 - suiSWidth(T, q), 21, q, SUI_RGB(255, 226, 120), SUI_RGB(12, 20, 44)); }
    hintSharpEnd(nitido); }

/* --- itens registrados: lista na tela de toque, aberta pelo Y --- */
static struct { bool aberta, toque; int sel; u32 *img; SBtxList *tx; int des;  bool solta; } rtL;
static const char *const kRtAtalho[4] = { "Y", "", "R + Y", "L + Y" };
static int rtLinha(int n) { for (int i = 0; i < 4; i++) if (P3DS_RemixLista[2 + i] && !n--) return i; return -1; }
static int rtTotal() { int n = 0; for (int i = 0; i < 4; i++) n += P3DS_RemixLista[2 + i] != 0; return n; }
static void rtFecha(int resp) { if (!rtL.aberta) return; rtL.aberta = false; P3DS_RemixLista[1] = resp; P3DS_RemixLista[0] = 0; cy.release = true; P3DS_CatchMask = 1;
    free(rtL.img); rtL.img = nullptr; P3DS_GpuInvalidateBot(); P3DS_TxOn = 0; txShownL = nullptr; BLINV; PSPNativeMemLog("[REMIX] lista de itens registrados: %d", resp); }
static const u32 *rtQuadro(bool txOk) {
    if (!rtL.aberta) { if (P3DS_RemixLista[0] != 1) return nullptr;
        if (cy.open || !(rtL.img = (u32 *)malloc(256 * 192 * 4))) { P3DS_RemixLista[0] = 0; return nullptr; }
        rtL.aberta = true; rtL.sel = 0; rtL.des = -1; rtL.toque = true; rtL.solta = false; P3DS_CatchMask = 1; }
    if (!P3DS_InField || P3DS_MenuOpen || P3DS_ConsoleOnBottom()) { rtFecha(0); return nullptr; }
    const int marca = rtL.sel * 2 + txOk;
    if (marca != rtL.des) { rtL.des = marca; if (!rtL.tx) rtL.tx = (SBtxList *)calloc(1, sizeof(SBtxList));
        const bool rec = txOk && rtL.tx; if (rec) btxBegin(*gBtx, rtL.img); const SUiText &T = rec ? kSuiText : kRtJogo; u32 *b = rtL.img;
        cc::frameT(b, T, "ITENS REGISTRADOS", "", 0, 0, nullptr, 0);
        for (int i = 0, n = rtTotal(); i < n; i++) { const int k = rtLinha(i), y = 28 + i * 34; const bool on = i == rtL.sel;
            if (on) cc::card(b, 6, y, 250, y + 30, SUI_RGB(255, 236, 140), SUI_RGB(238, 176, 52)); else cc::card(b, 6, y, 250, y + 30);
            T.draw(b, 18, y + 8, P3DS_RemixListaNome[k], on ? SUI_RGB(70, 40, 6) : cc::kTx, on ? SUI_RGB(255, 244, 190) : cc::kSh);
            cc::right(T, b, 240, y + 8, kRtAtalho[k], on ? SUI_RGB(120, 76, 14) : cc::kDim, on ? SUI_RGB(255, 244, 190) : cc::kSh); }
        cc::centre(T, b, 0, 256, 172, "A usa   B fecha", cc::kDim, cc::kSh);
        if (rec) btxEnd(*gBtx, *rtL.tx); else if (gBtx) gBtx->on = false; }
    if (txOk && rtL.tx) btxShow(rtL.tx); else P3DS_TxOn = 0;
    P3DS_OvN = 0; return rtL.img; }
static void rtTeclas(u32 kd, u32 kh) { const int n = rtTotal(); const bool toque = kh & KEY_TOUCH;
    if (!rtL.solta) { rtL.solta = !(kh & (KEY_A | KEY_B | KEY_Y | KEY_START | KEY_TOUCH)); return; } /* o Y que abriu a lista ainda esta apertado neste quadro */
    if (kd & (KEY_B | KEY_Y | KEY_START)) { rtFecha(0); return; }
    if (kd & KEY_A) { rtFecha(rtLinha(rtL.sel) + 1); return; }
    if (kd & (KEY_DUP | KEY_CPAD_UP)) rtL.sel = (rtL.sel + n - 1) % n; if (kd & (KEY_DDOWN | KEY_CPAD_DOWN)) rtL.sel = (rtL.sel + 1) % n;
    if (toque && !rtL.toque) { touchPosition tp; hidTouchRead(&tp); int x, y; rtL.toque = true;
        if (touchToDS(tp.px, tp.py, &x, &y)) { if (cc::hit(0, x, y) == -2) { rtFecha(0); return; } const int i = (y - 28) / 34; if (y >= 28 && i < n && (y - 28) % 34 < 31) { rtFecha(rtLinha(i) + 1); return; } } }
    rtL.toque = toque; }

/* --- mapa: passos que faltam para o Repelente acabar --- */
static void drawRepel(u32 *img) {
    const int n = P3DS_RemixRepel; if (n <= 0 || !P3DS_InField || P3DS_InBattle || P3DS_MenuOpen || !P3DS_CfgInt("repel_steps", 0) || !useGF()) return;
    char t[24]; snprintf(t, sizeof t, "Repelente: %d", n); const int w = P3DS_GameFontWidth34(1, t), x = 250 - w; topTouch();
    cc::rrect(img, x - 6, 3, 254, 17, 6, SUI_RGB(24, 34, 66), SUI_RGB(14, 20, 44), 200);
    P3DS_GameFontDraw34(img, 256, 256, 192, x, 4, t, n <= 20 ? SUI_RGB(255, 190, 110) : SUI_RGB(240, 246, 255), 1); }
