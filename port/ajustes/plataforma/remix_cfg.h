/* Remix: o que e fixo e como cada opcao comeca. Decisoes em docs/MUDANCAS.md.
   Incluido so por psp_ctru.c, por onde passa toda leitura do config.txt do jogo. */
#ifndef REMIX_CFG_H
#define REMIX_CFG_H

typedef struct { const char *key; int v; } RemixCfgRow;

/* Removido do remix: o valor e sempre este, mesmo que o config.txt diga outra coisa. */
static const RemixCfgRow kRemixFixed[] = {
    { "xmas", 0 }, { "daily_tasks", 0 }, { "event_any_mon", 0 }, { "ach_toasts", 0 }, { "pm_shortcuts", 0 },
    { "select_reset", 0 }, { "auto_run", 0 }, { "wild_mix", 0 }, { "b2_sprites", 0 },
    { "battle_anim_speed", 0 }, { "text_auto", 0 }, { "celebrations", 0 },
    { "credits_splash", 0 }, /* a tela de creditos do port ao abrir o jogo; os creditos estao em docs/CREDITOS.md */
};
/* e tambem toda chave que comeca com "cheat_" */

/* Valor de quem nao mexeu na opcao; o config.txt continua valendo. */
static const RemixCfgRow kRemixStart[] = {
    /* Velocidade: o port marca a memoria de video inteira como alterada em todo quadro, e a tela de baixo original era
       redesenhada a toa (~27 ms). A comparacao completa das entradas (BottomSame) ja decide quando redesenhar. */
    { "bottom_vramgen", 0 },
    /* ligadas */
    { "repel_prompt", 1 }, { "battery_warn", 1 }, { "premier_10", 1 }, { "everstone_sure", 1 }, { "center_fast", 1 }, { "bug_fixes", 1 }, { "party_heal", 1 }, { "use_many", 1 }, { "last_ball", 1 },
    { "wide_layouts", 1 }, { "wide_battle", 1 }, { "wide_boxes", 1 }, { "wide_menu_screens", 1 }, { "wide_menus", 1 }, { "wide_pokedex", 1 }, { "wide_pc", 1 },
    /* opcoes */
    { "friend_anytime", 0 }, { "forget_hms", 0 }, { "walker_shiny", 0 }, { "vitamin_max", 0 }, { "destiny_knot", 0 },
    { "boss_teams", 0 }, { "early_johto", 0 }, { "reusable_tms", 0 }, { "hm_free", 0 }, { "wild_vis", 0 }, { "wild_vis_alive", 1 }, { "dexnav", 0 }, { "contest_helper", 0 }, { "pg_flytap", 0 },
    { "town_life", 0 }, { "type_hint", 0 }, { "dmg_check", 0 }, { "catch_overlay", 0 }, { "summary_ivs", 0 }, { "pg_find", 0 },
    { "tracker", 0 }, { "shiny_suite", 0 }, { "hunt_counter", 0 }, { "hunt_stats", 0 }, { "shiny_rate", 0 },
    { "fast_text", 0 }, { "bottom_menu", 0 }, { "ambient_weather", 0 }, { "seasonal_trees", 0 }, { "steady_music", 0 }, { "mobile_pc", 0 },
    { "text_hold_b", 0 }, { "zl_run", 0 }, { "reset_skip_intro", 0 }, { "ribbon_check", 0 }, { "breed_tab", 0 }, { "audio_even", 0 },
    { "battle_area", 0 }, { "battle_boxes", 0 }, { "slot2", 0 },
    { "exp_mult", 0 }, { "exp_share6", 0 }, { "exp_share_start", 0 }, { "egg_one_cycle", 0 }, { "catch_exp", 0 }, { "level_cap", 0 }, { "hp_type", 0 }, { "pickup_note", 0 },
    { "no_field_poison", 0 }, { "no_idle_calls", 0 }, { "release_item", 0 },
    { "relearn", 0 }, { "party_rename", 0 }, { "swap_items", 0 }, { "battle_field", 0 }, { "pick_ball", 0 },
    { "bag_sort", 0 }, { "more_reg", 0 }, { "daycare_pc", 0 }, { "berry_time", 0 }, { "daily_leaders", 0 }, { "event_mons", 0 }, { "veterans", 0 }, { "strong_wild", 0 }, { "quest_notes", 0 }, { "kyogre_quest", 0 }, { "both_versions", 0 }, { "leader_cup", 0 }, { "silver_farewell", 0 }, { "safari_now", 0 }, { "kurt_now", 0 }, { "dex_items", 0 }, { "dex_bonus", 0 }, { "shiny_icon", 0 }, { "catch_swap", 0 }, { "speaker_name", 0 }, { "repel_steps", 0 },
    { "card_mon", 0 }, { "card_team", 0 }, { "card_line1", 0 }, { "card_line2", 0 }, { "card_stars", 0 }, { "card_photo", 0 },
    /* imagem e medicao */
    { "weather_fx", 0 }, { "long_showers", 0 }, { "fps_counter", 0 },
};

/* No 3DS comum: sem terceiro nucleo, sem 60 quadros. */
extern int P3DS_Comum;
static const char *const kRemixComum0[] = { "g3_thread", "fps60", "fps60_battle", "speedcheck" };

static int RemixCfgFixed(const char *key, int *v) {
    if (P3DS_Comum) for (unsigned i = 0; i < sizeof kRemixComum0 / sizeof kRemixComum0[0]; i++) if (!strcmp(key, kRemixComum0[i])) { *v = 0; return 1; }
    if (!strncmp(key, "cheat_", 6)) { *v = 0; return 1; }
    for (unsigned i = 0; i < sizeof kRemixFixed / sizeof kRemixFixed[0]; i++) if (!strcmp(key, kRemixFixed[i].key)) { *v = kRemixFixed[i].v; return 1; }
    return 0; }
static int RemixCfgStart(const char *key, int *v) {
    for (unsigned i = 0; i < sizeof kRemixStart / sizeof kRemixStart[0]; i++) if (!strcmp(key, kRemixStart[i].key)) { *v = kRemixStart[i].v; return 1; }
    return 0; }

#endif
