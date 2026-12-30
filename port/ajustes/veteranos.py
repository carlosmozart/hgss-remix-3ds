#!/usr/bin/env python3
"""Veteranos da Rota 28, do Monte Prata e da Caverna Cerulean (9586, opcao veterans; docs/CHEFES.md). Confere golpes, evolucao,
Nature e EVs, quebra as falas e escreve 9586_remix_veteranos.inc. Rodar depois de mudar algo: python port/ajustes/veteranos.py.
Os lugares foram escolhidos ao lado do caminho, em chao comum, sem fechar corredor (colisao lida da ROM em 30/12/2026)."""
import sys
from pathlib import Path

import confere_chefes as c
import eventos_textos as tx
import rotas_remix as rr
import treino_chefes as tc

# nome (ate 7 letras), classe, base (treinador da ROM que da a musica e o premio), personagem, mapa, x, z, olha para, falas, equipe
# falas: desafio, derrota, depois. equipe: especie, nivel, item, golpes
CIMA, BAIXO, ESQ, DIR = 'UP', 'DOWN', 'LEFT', 'RIGHT'
V = [
 ('Beto', 'CAMPER', 'CAMPER_JERRY', 'CAMPBOY_2', 'ROUTE_28', 883, 271, ESQ,
  'O Monte Prata fica logo ali. Só passa quem aguenta o caminho! Quer batalhar?', 'Que preparo o seu!', 'Lá em cima eles são bem mais fortes do que eu.',
  [('NOCTOWL', 69, '', 'AIR_SLASH HYPNOSIS SHADOW_BALL ROOST'), ('PILOSWINE', 69, '', 'EARTHQUAKE ICE_FANG STONE_EDGE ICE_SHARD'), ('URSARING', 70, 'SITRUS_BERRY', 'RETURN CRUNCH EARTHQUAKE SHADOW_CLAW')]),
 ('Marina', 'ACE_TRAINER_F', 'ACE_TRAINER_F_SALMA', 'GSWOMAN3', 'ROUTE_28', 851, 278, BAIXO,
  'Treino nesta rota desde pequena. Quer batalhar comigo?', 'Que força!', 'O meu FERALIGATR quer treinar mais um pouco.',
  [('XATU', 71, '', 'PSYCHIC SHADOW_BALL CONFUSE_RAY ROOST'), ('AMPHAROS', 71, '', 'THUNDERBOLT SIGNAL_BEAM POWER_GEM THUNDER_WAVE'), ('FERALIGATR', 72, 'SITRUS_BERRY', 'WATERFALL ICE_FANG CRUNCH DRAGON_DANCE')]),
 ('Renan', 'ACE_TRAINER_M', 'ACE_TRAINER_M_GAVEN_4', 'GSMAN3', 'ROUTE_28', 834, 282, CIMA,
  'Depois de mim, só a montanha. Mostre o que você sabe! Quer batalhar?', 'Pode subir. Você merece!', 'Dizem que alguém espera no topo, sem falar nada.',
  [('CROBAT', 73, '', 'CROSS_POISON AIR_SLASH CONFUSE_RAY U_TURN'), ('MEGANIUM', 73, 'LEFTOVERS', 'ENERGY_BALL SYNTHESIS LIGHT_SCREEN BODY_SLAM'), ('TYPHLOSION', 74, 'CHARCOAL', 'FLAMETHROWER FOCUS_BLAST SHADOW_CLAW SWIFT')]),

 ('Celso', 'BIRD_KEEPER_GS', 'BIRD_KEEPER_GS_VANCE_4', 'GSMAN2', 'MOUNT_SILVER_CAVE_1F', 43, 59, BAIXO,
  'As minhas aves conhecem cada corrente de ar desta montanha. Quer batalhar?', 'Caímos do céu!', 'Olhe por onde anda. A subida é longa.',
  [('SKARMORY', 73, 'LEFTOVERS', 'DRILL_PECK SPIKES STEEL_WING ROOST'), ('HONCHKROW', 73, '', 'NIGHT_SLASH DRILL_PECK SUCKER_PUNCH HEAT_WAVE'), ('STARAPTOR', 74, 'SHARP_BEAK', 'BRAVE_BIRD CLOSE_COMBAT RETURN QUICK_ATTACK')]),
 ('Zilda', 'MEDIUM', 'MEDIUM_DARCY', 'ITAKO', 'MOUNT_SILVER_CAVE_1F', 37, 43, BAIXO,
  'Os espíritos daqui falam de você. Quer ouvir em uma batalha?', 'Eles se calaram…', 'A montanha guarda muitas vozes.',
  [('HOUNDOOM', 74, '', 'FLAMETHROWER DARK_PULSE WILL_O_WISP NASTY_PLOT'), ('GENGAR', 74, '', 'SHADOW_BALL SLUDGE_BOMB THUNDERBOLT HYPNOSIS'), ('MISMAGIUS', 75, 'SPELL_TAG', 'SHADOW_BALL PSYCHIC CONFUSE_RAY POWER_GEM')]),
 ('Tadeu', 'HIKER', 'HIKER_EDWIN', 'MOUNT_2', 'MOUNT_SILVER_CAVE_1F', 37, 27, BAIXO,
  'Subo o Monte Prata todo ano, e ele nunca fica mais fácil. Quer batalhar?', 'Desabei como uma rocha!', 'Leve uma Corda de Fuga. Conselho de quem já se perdeu.',
  [('GOLEM', 74, '', 'EARTHQUAKE STONE_EDGE SUCKER_PUNCH EXPLOSION'), ('STEELIX', 74, 'LEFTOVERS', 'EARTHQUAKE GYRO_BALL STONE_EDGE CRUNCH'), ('RHYPERIOR', 75, 'HARD_STONE', 'STONE_EDGE EARTHQUAKE MEGAHORN HAMMER_ARM')]),
 ('Caio', 'BLACK_BELT', 'BLACK_BELT_MANFORD', 'GSFIGHTER', 'MOUNT_SILVER_CAVE_1F', 31, 15, DIR,
  'Treino aqui porque o frio não perdoa. Eu também não! Quer batalhar?', 'Osss! Boa luta!', 'Cem socos na parede, e depois volto a lutar.',
  [('HARIYAMA', 75, '', 'CLOSE_COMBAT STONE_EDGE KNOCK_OFF FAKE_OUT'), ('HERACROSS', 75, '', 'MEGAHORN CLOSE_COMBAT STONE_EDGE NIGHT_SLASH'), ('MACHAMP', 76, 'BLACK_BELT', 'DYNAMIC_PUNCH STONE_EDGE ICE_PUNCH BULLET_PUNCH')]),

 ('Nina', 'SKIER', 'SKIER_CADY', 'SKIERW', 'MOUNT_SILVER_CAVE_2F', 18, 30, CIMA,
  'Desci a encosta de esqui e parei aqui dentro! Já que nos achamos, quer batalhar?', 'Escorreguei!', 'Lá fora neva quase sempre. Agasalhe a sua equipe.',
  [('FROSLASS', 76, '', 'ICE_BEAM SHADOW_BALL THUNDERBOLT CONFUSE_RAY'), ('MAMOSWINE', 76, '', 'EARTHQUAKE ICE_FANG STONE_EDGE ICE_SHARD'), ('WEAVILE', 77, 'NEVERMELTICE', 'ICE_PUNCH NIGHT_SLASH BRICK_BREAK ICE_SHARD')]),
 ('Hugo', 'SCIENTIST_GS', 'SCIENTIST_GS_LINDEN', 'ASSISTANTM', 'MOUNT_SILVER_CAVE_2F', 24, 34, CIMA,
  'Estudo o campo magnético da montanha. Preciso de dados de batalha! Quer ajudar?', 'Resultado inesperado!', 'Vou refazer as contas. Obrigado pelos dados!',
  [('MAGNEZONE', 76, '', 'THUNDERBOLT FLASH_CANNON TRI_ATTACK THUNDER_WAVE'), ('PORYGON_Z', 76, '', 'TRI_ATTACK DARK_PULSE ICE_BEAM NASTY_PLOT'), ('METAGROSS', 77, 'METAL_COAT', 'METEOR_MASH EARTHQUAKE ZEN_HEADBUTT BULLET_PUNCH')]),
 ('Igor', 'PSYCHIC_M', 'PSYCHIC_M_FRANKLIN', 'MYSTERY_2', 'MOUNT_SILVER_CAVE_2F', 34, 14, ESQ,
  'Eu previ que você viria hoje. Só não vi quem vence. Quer batalhar?', 'Agora eu vejo!', 'O futuro muda a cada passo seu.',
  [('BRONZONG', 77, 'LEFTOVERS', 'GYRO_BALL EARTHQUAKE PSYCHIC HYPNOSIS'), ('ESPEON', 77, '', 'PSYCHIC SHADOW_BALL SIGNAL_BEAM MORNING_SUN'), ('GALLADE', 78, 'TWISTEDSPOON', 'PSYCHO_CUT CLOSE_COMBAT NIGHT_SLASH SWORDS_DANCE')]),
 ('Lara', 'ACE_TRAINER_F', 'ACE_TRAINER_F_SALMA', 'GSWOMAN3', 'MOUNT_SILVER_CAVE_2F', 15, 3, CIMA,
  'Quase ninguém chega a este andar. Quer batalhar?', 'Você é de outro nível!', 'Mais um pouco e você chega ao topo.',
  [('ROSERADE', 78, '', 'ENERGY_BALL SLUDGE_BOMB SHADOW_BALL SLEEP_POWDER'), ('LUCARIO', 78, '', 'AURA_SPHERE FLASH_CANNON DARK_PULSE EXTREME_SPEED'), ('MILOTIC', 79, 'LEFTOVERS', 'SURF ICE_BEAM RECOVER HYPNOSIS')]),

 ('Davi', 'ACE_TRAINER_M', 'ACE_TRAINER_M_GAVEN_4', 'GSMAN3', 'MOUNT_SILVER_CAVE_3F', 25, 16, BAIXO,
  'Perdi para o rapaz lá de cima. Desde então, treino aqui. Quer batalhar?', 'Você tem chance contra ele!', 'Ele não disse uma palavra, nem quando venceu.',
  [('GYARADOS', 79, '', 'WATERFALL ICE_FANG EARTHQUAKE DRAGON_DANCE'), ('SCIZOR', 79, '', 'BULLET_PUNCH X_SCISSOR SUPERPOWER SWORDS_DANCE'), ('SALAMENCE', 79, '', 'DRAGON_CLAW EARTHQUAKE FLAMETHROWER ROOST'), ('TYRANITAR', 80, 'SITRUS_BERRY', 'STONE_EDGE CRUNCH EARTHQUAKE ICE_PUNCH')]),
 ('Raul', 'DRAGON_TAMER', 'ACE_TRAINER_M_GAVEN_4', 'GSMAN3', 'MOUNT_SILVER_CAVE_3F', 15, 2, ESQ,
  'Depois desta porta está o topo. Os meus dragões guardam a passagem. Quer batalhar?', 'O topo é seu!', 'Respire fundo. Ele já sabe que você está aqui.',
  [('TOGEKISS', 81, '', 'AIR_SLASH AURA_SPHERE THUNDER_WAVE ROOST'), ('ARCANINE', 81, '', 'FLARE_BLITZ EXTREME_SPEED CRUNCH THUNDER_FANG'), ('GARCHOMP', 81, '', 'EARTHQUAKE DRAGON_CLAW STONE_EDGE FIRE_FANG'), ('DRAGONITE', 82, 'SITRUS_BERRY', 'OUTRAGE EXTREME_SPEED FIRE_PUNCH DRAGON_DANCE')]),

 ('Jonas', 'POKE_MANIAC', 'POKE_MANIAC_BRENT_4', 'MANIA', 'CERULEAN_CAVE_1F', 47, 36, DIR,
  'Vim atrás de Pokémon raros e achei você! Quer batalhar?', 'Que coleção a sua!', 'Dizem que há um Pokémon único no fundo da caverna.',
  [('PARASECT', 69, '', 'X_SCISSOR SEED_BOMB SPORE STUN_SPORE'), ('GOLDUCK', 69, '', 'SURF ICE_BEAM ZEN_HEADBUTT DISABLE'), ('WOBBUFFET', 70, 'LEFTOVERS', 'COUNTER MIRROR_COAT ENCORE SAFEGUARD')]),
 ('Edgar', 'SUPER_NERD', 'SUPER_NERD_CARY', 'GSASSISTANTM', 'CERULEAN_CAVE_1F', 35, 24, ESQ,
  'Os meus aparelhos enlouqueceram aqui dentro. Quer testar o que sobrou em uma batalha?', 'Curto-circuito!', 'Algo lá no fundo interfere em tudo.',
  [('LANTURN', 70, '', 'SURF THUNDERBOLT ICE_BEAM CONFUSE_RAY'), ('ELECTRODE', 70, '', 'THUNDERBOLT SIGNAL_BEAM LIGHT_SCREEN EXPLOSION'), ('MAGNEZONE', 71, 'MAGNET', 'THUNDERBOLT FLASH_CANNON TRI_ATTACK THUNDER_WAVE')]),
 ('Silas', 'FISHERMAN', 'FISHERMAN_TULLY_4', 'FISHING_2', 'CERULEAN_CAVE_2F', 50, 24, BAIXO,
  'A água daqui esconde peixes enormes. Nada mordeu, então quer batalhar?', 'Escapou da rede!', 'Vou jogar a linha de novo.',
  [('CROBAT', 71, '', 'CROSS_POISON AIR_SLASH CONFUSE_RAY U_TURN'), ('POLITOED', 71, '', 'SURF ICE_BEAM HYPNOSIS PSYCHIC'), ('KINGLER', 72, 'MYSTIC_WATER', 'CRABHAMMER X_SCISSOR ROCK_SLIDE SWORDS_DANCE')]),
 ('Mateus', 'SAGE', 'SAGE_NICO', 'BOZU', 'CERULEAN_CAVE_2F', 50, 37, CIMA,
  'O silêncio desta caverna ajuda a mente. Quer testar a sua em uma batalha?', 'Mente clara…', 'Volto a meditar. Vá em paz.',
  [('HYPNO', 72, '', 'PSYCHIC HYPNOSIS SHADOW_BALL NASTY_PLOT'), ('SLOWKING', 72, 'LEFTOVERS', 'SURF PSYCHIC SLACK_OFF NASTY_PLOT'), ('ALAKAZAM', 73, 'TWISTEDSPOON', 'PSYCHIC FOCUS_BLAST SHADOW_BALL RECOVER')]),
 ('Otávio', 'HIKER', 'HIKER_EDWIN', 'MOUNT_2', 'CERULEAN_CAVE_B1F', 30, 29, CIMA,
  'Cavei até aqui e não achei a saída. Pelo menos achei você! Quer batalhar?', 'Que pancada!', 'A saída é por onde mesmo?',
  [('DITTO', 73, 'QUICK_POWDER', 'TRANSFORM'), ('MACHAMP', 73, '', 'CROSS_CHOP STONE_EDGE ICE_PUNCH BULLET_PUNCH'), ('RHYPERIOR', 74, 'HARD_STONE', 'STONE_EDGE EARTHQUAKE MEGAHORN AVALANCHE')]),
 ('Sofia', 'ACE_TRAINER_F', 'ACE_TRAINER_F_SALMA', 'GSWOMAN3', 'CERULEAN_CAVE_B1F', 43, 9, ESQ,
  'Só os mais fortes chegam perto daquele Pokémon. Quer provar que é um deles?', 'Você provou!', 'Tenha cuidado com o que espera lá embaixo.',
  [('ABSOL', 75, '', 'NIGHT_SLASH PSYCHO_CUT SUPERPOWER SWORDS_DANCE'), ('UMBREON', 75, 'LEFTOVERS', 'DARK_PULSE CONFUSE_RAY MOONLIGHT TOXIC'), ('GENGAR', 76, 'SPELL_TAG', 'SHADOW_BALL SLUDGE_BOMB FOCUS_BLAST HYPNOSIS')]),
]
FIM = 'Volte amanhã para outra luta.'
RECUSA = 'Tudo bem. Estarei aqui.'

if __name__ == '__main__':
    tx.ESPECIES = list(tx.ESPECIES) + ['Feraligatr']
    erros = []
    s = ['// Gerado por veteranos.py. Nao editar. \\r = pagina nova.', 'static const Veterano sVeterano[] = {']
    por_mapa = {}
    assert len({v[0] for v in V}) == len(V)
    for nome, cl, base, spr, mapa, x, z, olha, *falas, eq in V:
        if len(nome) > 7: erros.append(f'{nome}: nome longo')
        k = por_mapa[mapa] = por_mapa.get(mapa, -1) + 1
        for pre, val, arq in (('TRAINERCLASS_', cl, 'trainer_class'), ('TRAINER_', base, 'trainers'), ('SPRITE_', spr, 'sprites'), ('MAP_', mapa, 'maps')):
            if f' {pre}{val} ' not in tc.le(f'include/constants/{arq}.h'): erros.append(f'{nome}: {pre}{val} nao existe')
        if tc.TR[tc.enum('include/constants/trainers.h', 'TRAINER_')[base]]['double']: erros.append(f'{nome}: base em dupla')
        q = [tx.quebra(f) for f in (falas[0], falas[1], falas[2] + '|' + FIM)]
        s += [f'    {{ MAP_{mapa}, {x}, {z}, SPRITE_{spr}, TRAINER_{base}, TRAINERCLASS_{cl}, {k}, MOVEMENT_FACE_{olha}, {len(eq)}, "{nome}",',
              '        { ' + ', '.join(f'"{t}"' for t in q) + ' },', '        {']
        for e, lv, item, g in eq:
            g = g.split()
            if rr.evolui(e, lv) != e: erros.append(f'{nome}: {e} {lv} evolui para {rr.evolui(e, lv)}')
            if item and item not in c.item: erros.append(f'{nome}: item {item}')
            erros += [f'{nome}: {e} nao aprende {m}' for m in g if not c.como(e, m, lv)]
            n, ev = tc.treino(e, lv, item, g)
            s.append(f'            {{ SPECIES_{e}, ITEM_{item or "NONE"}, {lv}, NATURE_{n}, {{ {", ".join(str(ev.get(a, 0)) for a in tc.ORDEM)} }}, {{ {", ".join("MOVE_" + m for m in g)} }} }},')
        s += ['        } },']
    s += ['};', f'static const char sRecusa[] = "{tx.quebra(RECUSA)}";', '']
    if erros: sys.exit('\n'.join(erros))
    Path(__file__).with_name('9586_remix_veteranos.inc').write_text('\n'.join(s), encoding='utf-8', newline='\n')
    # a lista para ler
    f = lambda e: {'PORYGON_Z': 'Porygon-Z'}.get(e, e.title())
    olho = {'ROUTE_28': 'Rota 28', 'MOUNT_SILVER_CAVE_1F': 'Monte Prata, 1º andar', 'MOUNT_SILVER_CAVE_2F': 'Monte Prata, 2º andar', 'MOUNT_SILVER_CAVE_3F': 'Monte Prata, 3º andar',
            'CERULEAN_CAVE_1F': 'Caverna Cerulean, 1º andar', 'CERULEAN_CAVE_2F': 'Caverna Cerulean, 2º andar', 'CERULEAN_CAVE_B1F': 'Caverna Cerulean, subsolo'}
    classe = {}
    linhas = (tc.A.parents[1] / 'tools/locales/pt_br/msg/0730.txt').read_text(encoding='utf-8').splitlines()
    for a, b in zip(linhas, linhas[1:]):
        if a[:1] == '[': classe[int(a[1:a.index(']')])] = b
    CL = tc.enum('include/constants/trainer_class.h', 'TRAINERCLASS_')
    t = [f'| {olho[v[4]]} | {classe[CL[v[1]]]} {v[0]} | {", ".join(f(m[0]) + " " + str(m[1]) for m in v[-1])} |' for v in V]
    (tc.A.parents[1] / 'docs/VETERANOS.md').write_text('''# Veteranos: Rota 28, Monte Prata e Caverna Cerulean

Gerado por `port/ajustes/veteranos.py`; não editar à mão. Opção **Veteranos** (`veterans`), desligada no início.

São 19 treinadores novos, que aparecem depois da Liga. Eles não desafiam ninguém pelo olhar: fale com eles e responda Sim.
Cada um aceita uma vitória por dia e diz quando voltar. Perder leva ao Centro Pokémon, como em qualquer batalha.
O cume continua só com o Red.

**PKHeX:** sem efeito. Os treinadores não entram no save; só fica a marca do dia, que o jogo apaga sozinho.

| Lugar | Treinador | Equipe |
|---|---|---|
''' + '\n'.join(t) + '\n', encoding='utf-8', newline='\n')
    print(len(V), 'veteranos')
