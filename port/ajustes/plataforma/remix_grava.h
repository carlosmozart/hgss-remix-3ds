/* remix: gravacao das opcoes em segundo plano. Incluido so por psp_ctru.c, no lugar do P3DS_CfgWrite do port, que lia, regravava
   e relia o config.txt no cartao a cada troca, com o jogo parado. Agora a troca vale na hora na copia da memoria, e uma tarefa
   grava uma vez so, 0,4 s depois da ultima troca. Fechar o jogo, HOME e tampa chamam P3DS_CfgFlush antes. */
#ifndef CFG_ARQ
#define CFG_ARQ "sdmc:/3ds/soulsilver3ds/config.txt"
#endif
static LightLock cfgIo; static LightEvent cfgEv; static Thread cfgTh; static int cfgBgInit;
static volatile int cfgDirty, cfgStop; static volatile unsigned cfgSeq;

/* Grava o que estiver pendente. 1 = nada pendente ou gravado. */
int P3DS_CfgFlush(void) {
    static char out[sizeof cfgBuf]; int n = -1, ok = 1;
    if (!cfgBgInit) return 1;
    LightLock_Lock(&cfgIo);
    LightLock_Lock(&cfgLk); if (cfgDirty && cfgLen >= 0) { n = cfgLen; memcpy(out, cfgBuf, (size_t)n); cfgDirty = 0; } LightLock_Unlock(&cfgLk);
    if (n >= 0) { u64 t0 = svcGetSystemTick(); /* sem truncar antes: se a luz cair no meio, o arquivo antigo nao some */
        int fd = open(CFG_ARQ, O_WRONLY | O_CREAT, 0666); ok = fd >= 0;
        if (ok) { ok = write(fd, out, (size_t)n) == n && ftruncate(fd, n) == 0; if (close(fd)) ok = 0; }
        if (!ok) cfgDirty = 1;
        PSPNativeMemLog("[CFG] config.txt %s (%d bytes, %u us)", ok ? "saved" : "WRITE FAILED", n, (unsigned)((svcGetSystemTick() - t0) / CPU_TICKS_PER_USEC)); }
    LightLock_Unlock(&cfgIo); return ok;
}
void P3DS_ThreadGuard(const char *name);
static void cfgWorker(void *arg) { (void)arg; P3DS_ThreadGuard("cfgsave");
    while (!cfgStop) { LightEvent_Wait(&cfgEv);
        for (int falhas = 0; cfgDirty && !cfgStop && falhas < 5;) { unsigned s; int v = 0;
            do { s = cfgSeq; svcSleepThread(400000000LL); } while (s != cfgSeq && ++v < 10 && !cfgStop);
            if (!P3DS_CfgFlush()) falhas++; } }
}
/* Fim do jogo: a tarefa precisa acabar antes de voltar ao Homebrew Launcher. */
int P3DS_CfgEnd(void) { int ok = 1; cfgStop = 1;
    if (cfgTh) { LightEvent_Signal(&cfgEv); ok = threadJoin(cfgTh, 1500000000ULL) == 0; if (ok) { threadFree(cfgTh); cfgTh = NULL; } }
    P3DS_CfgFlush(); return ok; }

void P3DS_CfgWrite(const char *key, int val) {
    { int rv; if (RemixCfgFixed(key, &rv)) return; }
    (void)P3DS_CfgInt(key, 0); /* garante a copia na memoria */
    static char novo[sizeof cfgBuf]; size_t n = 0, kn = strlen(key); int feito = 0, cheio, mudou = 0;
    LightLock_Lock(&cfgLk);
    if (!cfgBgInit) { LightLock_Init(&cfgIo); LightEvent_Init(&cfgEv, RESET_ONESHOT); cfgBgInit = 1; }
    cheio = cfgLen < 0 || cfgLen >= (int)sizeof cfgBuf - 1; /* maior que a memoria: gravar cortaria o fim */
    for (const char *p = cfgBuf; !cheio && *p;) { const char *e = strchr(p, '\n'); size_t l = e ? (size_t)(e - p) : strlen(p); char lin[64]; const char *q = p; size_t m = l;
        p += l + (e != NULL);
        if (!strncmp(q, key, kn) && q[kn] == '=') { if (feito++) continue; m = (size_t)snprintf(lin, sizeof lin, "%s=%d", key, val); q = lin; }
        if (n + m + 2 > sizeof novo) { cheio = 1; break; } memcpy(novo + n, q, m); n += m; novo[n++] = '\n'; }
    if (!cheio && !feito) { int w = snprintf(novo + n, sizeof novo - n, "%s=%d\n", key, val); if (w < 0 || (size_t)w >= sizeof novo - n) cheio = 1; else n += (size_t)w; }
    if (!cheio) { novo[n] = 0; mudou = (int)n != cfgLen || memcmp(novo, cfgBuf, n); memcpy(cfgBuf, novo, n + 1); cfgLen = (int)n; memset(cfgc, 0, sizeof cfgc);
        if (mudou) { cfgSeq++; cfgDirty = 1; } }
    LightLock_Unlock(&cfgLk);
    if (cheio) PSPNativeMemLog("[MENU] config.txt: %s=%d WRITE FAILED (file too big)", key, val);
    else PSPNativeMemLog("[MENU] config.txt: %s=%d%s", key, val, mudou ? "" : " (same)");
    if (!mudou) return;
    if (!cfgTh && !cfgStop) cfgTh = threadCreate(cfgWorker, NULL, 0x4000, 0x30, -2, false);
    if (cfgTh) LightEvent_Signal(&cfgEv); else P3DS_CfgFlush();
}
