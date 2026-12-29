/* Teste de remix_grava.h no PC:  gcc -Wall -fsanitize=address,undefined -pthread teste_grava.c -o t && ./t */
#include <assert.h>
#include <fcntl.h>
#include <pthread.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <stdbool.h>
typedef uint64_t u64; typedef pthread_mutex_t LightLock; typedef struct { pthread_mutex_t m; pthread_cond_t c; int s; } LightEvent; typedef pthread_t *Thread;
#define RESET_ONESHOT 0
#define CPU_TICKS_PER_USEC 268
static void LightLock_Init(LightLock *l) { pthread_mutex_init(l, 0); }
static void LightLock_Lock(LightLock *l) { pthread_mutex_lock(l); }
static void LightLock_Unlock(LightLock *l) { pthread_mutex_unlock(l); }
static void LightEvent_Init(LightEvent *e, int r) { (void)r; pthread_mutex_init(&e->m, 0); pthread_cond_init(&e->c, 0); e->s = 0; }
static void LightEvent_Signal(LightEvent *e) { pthread_mutex_lock(&e->m); e->s = 1; pthread_cond_signal(&e->c); pthread_mutex_unlock(&e->m); }
static void LightEvent_Wait(LightEvent *e) { pthread_mutex_lock(&e->m); while (!e->s) pthread_cond_wait(&e->c, &e->m); e->s = 0; pthread_mutex_unlock(&e->m); }
static void svcSleepThread(long long ns) { usleep((unsigned)(ns / 1000)); }
static u64 svcGetSystemTick(void) { return 0; }
static void (*alvo)(void *); static void *tramp(void *a) { alvo(a); return 0; }
static Thread threadCreate(void (*f)(void *), void *a, size_t t, int p, int c, int d) { (void)t; (void)p; (void)c; (void)d; Thread th = malloc(sizeof *th); alvo = f; pthread_create(th, 0, tramp, a); return th; }
static int threadJoin(Thread t, u64 n) { (void)n; return pthread_join(*t, 0); }
static void threadFree(Thread t) { free(t); }
void P3DS_ThreadGuard(const char *n) { (void)n; }
static int gravacoes; static void PSPNativeMemLog(const char *f, ...) { if (strstr(f, "[CFG] config.txt %s")) gravacoes++; }
static int RemixCfgFixed(const char *k, int *v) { *v = 0; return !strcmp(k, "xmas"); }
static char cfgBuf[16384]; static int cfgLen = -1; static LightLock cfgLk = PTHREAD_MUTEX_INITIALIZER; static int cfgc[4];
static void carrega(void) { FILE *f = fopen("config_teste.txt", "r"); cfgLen = 0; if (f) { cfgLen = (int)fread(cfgBuf, 1, sizeof cfgBuf - 1, f); fclose(f); } cfgBuf[cfgLen] = 0; }
int P3DS_CfgInt(const char *k, int d) { (void)k; if (cfgLen < 0) carrega(); return d; }
#define CFG_ARQ "config_teste.txt"
#include "remix_grava.h"
static void poe(const char *t) { FILE *f = fopen("config_teste.txt", "w"); fputs(t, f); fclose(f); cfgLen = -1; }
static void confere(const char *t) { static char b[20000]; FILE *f = fopen("config_teste.txt", "r"); assert(f); b[fread(b, 1, sizeof b - 1, f)] = 0; fclose(f); if (strcmp(b, t)) { printf("esperava:\n%s\nveio:\n%s\n", t, b); exit(1); } }
int main(void) {
    poe("# nota\r\na=1\nab=7\nb=2\na=3\nfim=9"); /* comentario, chave repetida, prefixo igual, sem quebra no fim */
    P3DS_CfgWrite("a", 5); confere("# nota\r\na=1\nab=7\nb=2\na=3\nfim=9"); /* ainda nao gravou */
    assert(P3DS_CfgFlush()); confere("# nota\r\na=5\nab=7\nb=2\nfim=9\n");   /* HOME ou tampa */
    int g = gravacoes; P3DS_CfgWrite("a", 5); P3DS_CfgFlush(); assert(gravacoes == g); /* igual: nao grava */
    P3DS_CfgWrite("xmas", 1); P3DS_CfgFlush(); assert(gravacoes == g);
    for (int i = 0; i < 40; i++) { P3DS_CfgWrite("b", i); usleep(10000); }
    P3DS_CfgWrite("nova", -4); sleep(1); confere("# nota\r\na=5\nab=7\nb=39\nfim=9\nnova=-4\n");
    printf("41 trocas, %d gravacao(oes)\n", gravacoes - g); assert(gravacoes - g <= 2);
    P3DS_CfgWrite("nova", 1); P3DS_CfgWrite("fim", 100); assert(P3DS_CfgEnd()); confere("# nota\r\na=5\nab=7\nb=39\nfim=100\nnova=1\n"); /* fechar logo depois */
    P3DS_CfgWrite("a", 6); confere("# nota\r\na=6\nab=7\nb=39\nfim=100\nnova=1\n"); /* depois do fim: grava na hora */
    unlink("config_teste.txt"); cfgLen = -1; P3DS_CfgWrite("a", 1); confere("a=1\n");
    static char g2[17001]; memset(g2, 'x', 17000); g2[16000] = '\n'; poe(g2); P3DS_CfgWrite("a", 2); P3DS_CfgFlush(); confere(g2); /* grande demais: nao mexe */
    unlink("config_teste.txt"); puts("grava ok"); return 0; }
