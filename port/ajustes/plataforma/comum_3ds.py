"""Remix: 3DS comum. O mesmo programa serve aos dois consoles; o que muda e decidido ao abrir por P3DS_Comum, que vale 1 quando o
jogo recebe menos de 110 MB (o .cia do New 3DS recebe 124; o do 3DS comum, 96). No New 3DS nada disto roda. docs/3DS-COMUM.md."""


def aplicar(troca):
    z = 'heapwait3ds.c'
    troca(z, '#define HEAP_WANT (80u << 20)\n#define HEAP_LOW  (64u << 20)\n',
          '#define HEAP_WANT ((P3DS_Comum ? 50u : 80u) << 20)\n#define HEAP_LOW  ((P3DS_Comum ? 44u : 64u) << 20)\nint P3DS_Comum; /* remix: 3DS comum */\n')
    troca(z, '    return (u32)(mx - cur) & ~0xFFFu;\n', '    P3DS_Comum = mx < (110ll << 20);\n    return (u32)(mx - cur) & ~0xFFFu;\n')
    troca('main3ds.c', 'if (P3DS_HeapFreeFinal < (64u << 20)) {', 'extern int P3DS_Comum; if (P3DS_HeapFreeFinal < ((P3DS_Comum ? 44u : 64u) << 20)) {')
    # O terceiro nucleo nao existe: recusa a criacao aqui, e o port faz o trabalho no nucleo principal.
    fim = '    fake_heap_start = (char *)__ctru_heap; fake_heap_end = fake_heap_start + __ctru_heap_size;\n}\n'
    troca(z, fim, fim + '''
Thread __real_threadCreate(ThreadFunc f, void *a, size_t s, int p, int c, bool d);
Thread __wrap_threadCreate(ThreadFunc f, void *a, size_t s, int p, int c, bool d) { return P3DS_Comum && c >= 2 ? NULL : __real_threadCreate(f, a, s, p, c, d); }
''')
    troca('../full/Makefile', 'P3WRAP := -Wl,--wrap=Bag_Main,', 'P3WRAP := -Wl,--wrap=threadCreate,--wrap=Bag_Main,')
    # O teste de folga do port nao segura: a memoria enchia e a musica perdia notas.
    z = 'romcache3ds.c'
    troca(z, '    if (mb > 32) mb = 32;\n', '    if (mb > 32) mb = 32;\n    { extern int P3DS_Comum; if (P3DS_Comum && mb > 8) mb = 8; } /* remix */\n')
    troca(z, 'if (pfCfg < 0) { pfCfg = 1; FILE *f', 'if (pfCfg < 0) { extern int P3DS_Comum; pfCfg = !P3DS_Comum; FILE *f')
    # Sem 60 quadros nem 3D: nao ha tempo nem segundo desenhista para isso.
    z = 'gpuscale.c'
    troca(z, 'void P3DS_SetFps60Battle(int v) { f60BtlCfg = v != 0;', 'extern int P3DS_Comum;\nvoid P3DS_SetFps60Battle(int v) { f60BtlCfg = v != 0 && !P3DS_Comum;')
    troca(z, 'void P3DS_SetFps60(int v) { f60Cfg = v < 0 ? 0 :', 'void P3DS_SetFps60(int v) { f60Cfg = v < 0 || P3DS_Comum ? 0 :')
    troca('g3soft.cpp', 'extern "C" void P3DS_SetG3Thread(int v){gtCfgWant=v<0?0:', 'extern "C" int P3DS_Comum;\nextern "C" void P3DS_SetG3Thread(int v){gtCfgWant=v<0||P3DS_Comum?0:')
    z = 'render3ds.cpp'
    troca(z, 'static float p3dsSlider(){static int v=-1;', 'extern "C" int P3DS_Comum;\nstatic float p3dsSlider(){if(P3DS_Comum)return 0.0f;static int v=-1;')
    # Sem o ajudante, a tela de baixo era refeita inteira em todo quadro (~26 ms); drawEngineB so refaz quando algo muda.
    troca(z, ' if(gcOK){if(!async&&!bGpuFrame)for(unsigned line=0;line<192;line++){GPU::VCount=line;engineB.CheckWindows(line);renderer.DrawSprites(line,&engineB);renderer.DrawScanline(line,&engineB);}\n',
          ' if(!async)drawEngineB(); /* remix */\n if(gcOK){\n')
    troca(z, '\n  if(!async&&!gcOK&&!bGpuFrame){engineB.CheckWindows(line);renderer.DrawSprites(line,&engineB);renderer.DrawScanline(line,&engineB);}}\n', '}\n')
    # Bolsa, resumo e Pokedex: a placa de video recusava estas telas, e o processador levava de 29 a 42 ms por quadro na de cima.
    # A camada 3D pode misturar sobre as camadas de baixo quando todas sao segundo alvo; um sprite transparente, quando nao cobre outro.
    z = 'gpucomp.c'
    troca(z, 'static int rejects3DBlend(const u8 *regs, u32 dc, u16 bl) {\n', '''extern int P3DS_Comum; static int gcAskB; static u32 gcBelow, gcSecond;
static int comum3D(const u8 *regs, u32 dc, u16 bl) {
    return P3DS_Comum && P3DS_FpsTweaks() >= 4 && (dc & 0x108) == 0x108 && !(bl & 0x3E) && ((bl >> 6) & 3) == 1 &&
           (bl & 0x3F00) && (bl & 0x3F00) != 0x3F00 && !(rg(regs, 0x350) & 0x7FFF);
}
static int rejects3DBlend(const u8 *regs, u32 dc, u16 bl) {
    if (comum3D(regs, dc, bl)) return 0;
''')
    troca(z, '} if ((a0 >> 10) & 3) return 2048;\n', '} { const unsigned om = (a0 >> 10) & 3; if (om && (om == 3 || !P3DS_Comum || gcAskB || !P3DS_GcBlendOn || capCand(dc))) return 2048; }\n')
    troca(z, ' unsigned reject=P3DS_GcEligible((const u8*)regs,oam);', ' gcAskB=1;unsigned reject=P3DS_GcEligible((const u8*)regs,oam);gcAskB=0;')
    troca(z, 'static void drawOBJ(const u16 *oam, const u8 *ov, u32 dc, unsigned prio) {\n    gcTitleScale=0;\n',
          '''static struct { s16 x0, y0, x1, y1; } gcRc[128]; static int gcRn;
/* remix: 1 = o sprite toca um ja desenhado neste quadro (no DS so o de cima aparece, misturado ao fundo) */
static int comumRect(u16 a0, u16 a1, int w, int h, int semi) {
    if ((a0 & 0x300) == 0x300) { w *= 2; h *= 2; }
    int x = (s32)((u32)a1 << 23) >> 23, y = a0 & 255, hit = 0; if (y >= 192) y -= 256;
    if (semi) for (int i = 0; i < gcRn && !hit; i++) hit = x < gcRc[i].x1 && x + w > gcRc[i].x0 && y < gcRc[i].y1 && y + h > gcRc[i].y0;
    if (gcRn < 128) { gcRc[gcRn].x0 = x; gcRc[gcRn].y0 = y; gcRc[gcRn].x1 = x + w; gcRc[gcRn].y1 = y + h; gcRn++; }
    return hit;
}
/* remix: 1 = alguma camada de texto ja desenhada cobre todo o retangulo com pontos solidos, e a cor de fundo nao aparece ali.
   Sem isso, onde a cor de fundo nao e segundo alvo, o DS nao mistura e a placa misturaria. */
static const u8 *gcRegs, *gcBgv; static u8 gcOpV[4][1024];
static int comumSolido(u32 dc, int x0, int y0, int x1, int y1) {
    if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 > 256) x1 = 256; if (y1 > 192) y1 = 192;
    if (x0 >= x1 || y0 >= y1) return 1;
    for (int i = 3; i >= 0; i--) { if (!(gcBelow & (1u << i)) || (i == 0 && (dc & 8))) continue;
        const u16 cnt = rh(gcRegs, 8 + i * 2); const unsigned sz = cnt >> 14, w = (sz & 1) ? 64 : 32, h = (sz & 2) ? 64 : 32, n = (cnt & 0x80) ? 64 : 32;
        const unsigned charb = ((cnt >> 2) & 15) * 0x4000 + ((dc >> 24) & 7) * 0x10000, mapb = ((cnt >> 8) & 31) * 0x800 + ((dc >> 27) & 7) * 0x10000;
        const unsigned hx = rh(gcRegs, 0x10 + i * 4) & 511, vy = rh(gcRegs, 0x12 + i * 4) & 511; int ok = 1;
        for (unsigned ty = (y0 + vy) >> 3; ok && ty <= (y1 - 1 + vy) >> 3; ty++) for (unsigned tx = (x0 + hx) >> 3; ok && tx <= (x1 - 1 + hx) >> 3; tx++) {
            const unsigned X = tx & (w - 1), Y = ty & (h - 1);
            const unsigned me = *(const u16 *)(gcBgv + ((mapb + ((X >> 5) + (Y >> 5) * (w >> 5)) * 0x800 + ((Y & 31) * 32 + (X & 31)) * 2) & 0x7FFFF)) & 0x3FF;
            u8 *v = &gcOpV[i][me];
            if (!*v) { const u8 *d = gcBgv + ((charb + me * n) & 0x7FFFF); *v = 1;
                for (unsigned k = 0; k < n && *v; k++) if (n == 64 ? !d[k] : !(d[k] & 15) || !(d[k] >> 4)) *v = 2;
                if (*v == 1) *v = 3; }
            ok = *v == 3; }
        if (ok) return 1; }
    return 0;
}
static void drawOBJ(const u16 *oam, const u8 *ov, u32 dc, unsigned prio) {
    gcTitleScale=0; const int fx0 = bat[nb - 1].fx; int fxN = fx0;
''')
    troca(z, '        if(a0&0x100){drawAffineOBJ(', '''        if (P3DS_Comum && !gcEngineB) { const unsigned om = (a0 >> 10) & 3; if (om == 2) continue;  /* sprite de janela, com a janela desligada: nao aparece */
            const int hit = comumRect(a0, a1, w, hh, om == 1), f = om == 1 ? 1 : fx0, m2 = (a0 & 0x300) == 0x300 ? 2 : 1;
            const int sx = (s32)((u32)a1 << 23) >> 23, sy = (a0 & 255) >= 192 ? (a0 & 255) - 256 : (a0 & 255);
            if (om == 1 && (hit || (gcBelow & ~gcSecond) || nb > 28 || (!(gcSecond & 0x20) && !comumSolido(dc, sx, sy, sx + w * m2, sy + hh * m2)))) { rejNote((u16)(gcSecond << 8), (u16)gcBelow, dc, hit ? 7 : 8); fail = 1; return; }
            if (f != fxN) { batchEnd(); batchBegin(0, f); fxN = f; } }
        if(a0&0x100){drawAffineOBJ(''')
    troca(z, 'const unsigned q0 = nq; drawOBJ(oam, objv, dc, p); batchEnd();', 'const unsigned q0 = nq; gcBelow = belowM & ~0x10u; gcSecond = secondM; drawOBJ(oam, objv, dc, p); batchEnd();')
    troca(z, '    u32 belowM = 0; int usedFx = 0;\n', '    u32 belowM = 0; int usedFx = 0; gcRn = 0; gcRegs = regs; gcBgv = bgv; if (P3DS_Comum && !gcEngineB) memset(gcOpV, 0, sizeof gcOpV); const int rx3 = !gcEngineB && comum3D(regs, dc, (u16)bl);\n')
    troca(z, 'if (i == 0 && (dc & 8)) { if (fx == 1) {', 'if (i == 0 && (dc & 8)) { gcBelow = belowM & ~0x10u; if (rx3 ? !belowM || (belowM & ~secondM) || (!(secondM & 0x20) && !comumSolido(dc, 0, 0, 256, 192)) : fx == 1) {')
    troca(z, 'batchBegin(1, fx); bat[nb - 1].count = 6;', 'batchBegin(1, rx3 ? 0 : fx); bat[nb - 1].count = 6;')
    troca(z, '    const int b3 = has3d && P3DS_FpsTweaks() >= 4 && (bl & 0x3F) == 0', '    const int b3 = rx3 ? has3d : has3d && P3DS_FpsTweaks() >= 4 && (bl & 0x3F) == 0')
    # Laterais da Bolsa e do resumo: liam o desenho 3D de volta em todo quadro (~30 ms), e nas laterais nao ha 3D. Se o miolo feito
    # pela placa so difere do daqui em pontos sem 3D (as pontas das caixas), guarda as laterais e esses pontos, ate algo 2D mudar.
    z = 'widecomp.c'
    troca(z, 'static u32 cHash; static int cValid;\n', 'static u32 cHash; static int cValid;\nint WC_Gpu, WC_Pontos; static int cMesmo; static u32 cHash2D; static u8 cPonto[256 * 192 / 8]; /* remix */\n')
    troca(z, 'int WC_Compose(const WcPlan *p, const u8 *R, const WcSrc *S, u32 *center, u32 *strip) {\n', '''int WC_SoLaterais(const WcPlan *p, const u8 *R, const WcSrc *S, u32 *strip) {
    if (!cValid || !cMesmo || WC_Check(p, R, 1) || inputHash(p, R, S) != cHash2D) return 0;
    memcpy(strip, cStrip, sizeof cStrip); return 2;
}
void WC_PoePontos(u32 *center) { for (int k = 0; k < 256 * 192 / 8; k++) if (cPonto[k]) for (int j = 0; j < 8; j++) if (cPonto[k] >> j & 1) center[k * 8 + j] = cCenter[k * 8 + j]; }
int WC_Ultima(u32 *center, u32 *strip) { if (!cValid) return 0; memcpy(center, cCenter, sizeof cCenter); memcpy(strip, cStrip, sizeof cStrip); return 2; }
int WC_Compose(const WcPlan *p, const u8 *R, const WcSrc *S, u32 *center, u32 *strip) {
''')
    troca(z, '    if (dc & 8) h = hashSpan(h, (const u8 *)S->frame3d, 256 * 192 * 4);\n    if (cValid', '    const u32 h2D = h;\n    if (dc & 8) h = hashSpan(h, (const u8 *)S->frame3d, 256 * 192 * 4);\n    if (cValid')
    troca(z, '    if (!composeNow(p, R, S, center, strip, 0)) return 0;\n    memcpy(cCenter, center,', '''    if (WC_Gpu && (dc & 8)) { cValid = 0; if (!composeNow(p, R, S, cCenter, cStrip, 0)) return 0;
        int n = 0, e = 0; memset(cPonto, 0, sizeof cPonto); for (int i = 0; i < 256 * 192; i++) { const u32 a = cCenter[i], b = center[i]; if (((a ^ b) & 0xF0F0F0u) && (abs((int)(a & 255) - (int)(b & 255)) > 12 ||
            abs((int)((a >> 8) & 255) - (int)((b >> 8) & 255)) > 12 || abs((int)((a >> 16) & 255) - (int)((b >> 16) & 255)) > 12)) { if (S->frame3d[i] >> 24) e++; else { n++; cPonto[i >> 3] |= 1 << (i & 7); } } }
        cMesmo = e < 100 && n < 2000; WC_Pontos = n; cHash2D = h2D; cHash = h; cValid = 1;
        { static int l = -1; if (l != cMesmo) { l = cMesmo; PSPNativeMemLog("[WIDE] remix: laterais guardadas %d (no miolo diferem %d pontos sem 3D, %d com)", l, n, e); } }
        memcpy(center, cCenter, sizeof cCenter); memcpy(strip, cStrip, sizeof cStrip); return 1; }
    cMesmo = 0;
    if (!composeNow(p, R, S, center, strip, 0)) return 0;
    memcpy(cCenter, center,''')
    z = 'render3ds.cpp'
    troca(z, '   if(eng==0){G3G_DirectResolveWhy(6);topTouch();}\n', '')
    troca(z, 'static int gcEligible(){', 'extern "C" int WC_Gpu,WC_Pontos,WC_SoLaterais(const WcPlan*,const u8*,const WcSrc*,u32*);extern "C" void WC_PoePontos(u32*);extern "C" int WC_Ultima(u32*,u32*);\nstatic int gcEligible(){')
    troca(z, 'const int r=WC_Compose(&wlPlan,R,&ws,(u32*)display[eng],P3DS_WideFillBuf);',
          'WC_Gpu=P3DS_Comum&&gcDone&&eng==0;'
          'int r=WC_Gpu&&(*(const u32*)R&8)?WC_SoLaterais(&wlPlan,R,&ws,P3DS_WideFillBuf):0;if(r&&WC_Pontos){topTouch();WC_PoePontos((u32*)display[0]);}'
          # Tela em movimento (o Pokemon se animando): refazer custa de 30 a 50 ms; os dois quadros seguintes repetem a imagem.
          'static int pula;static const char*nome;'
          'if(!r&&P3DS_Comum&&eng==0&&pula>0&&nome==P3DS_WideScreenName){pula--;topTouch();r=WC_Ultima((u32*)display[0],P3DS_WideFillBuf);}'
          'if(!r){if(eng==0){G3G_DirectResolveWhy(6);topTouch();}const u64 tc=svcGetSystemTick();r=WC_Compose(&wlPlan,R,&ws,(u32*)display[eng],P3DS_WideFillBuf);'
          'pula=r==1&&eng==0&&svcGetSystemTick()-tc>12000*CPU_TICKS_PER_USEC?2:0;nome=P3DS_WideScreenName;}')
    # Pacote do 3DS comum, junto com o outro.
    troca('../full/Makefile', '-minor $(CIA_MINOR) -micro $(CIA_MICRO)\n', '''-minor $(CIA_MINOR) -micro $(CIA_MICRO)
	python3 cia/remix_comum.py cia/soulsilver3ds.rsf build/cia/comum.rsf
	$(MAKEROM) -f cia -o soulsilver3ds-comum.cia -elf soulsilver3ds.elf -rsf build/cia/comum.rsf -icon build/cia/icon.icn -banner build/cia/banner.bnr -exefslogo -target t -major $(CIA_MAJOR) -minor $(CIA_MINOR) -micro $(CIA_MICRO)
''')
