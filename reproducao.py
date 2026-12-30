import json
import os
import random

import pygame
from mutagen import File

from aprendizado import calcular_pesos
from config import pasta_musicas, arquivo_curtidas, arquivo_tempo

#arquivo que está tocando
musica_atual = None

#peso das músicas que nunca tocaram
PESO_PADRAO = 0.5

pygame.mixer.init()


def tocar_musica():
    #sem global, a variável de fora não muda
    global musica_atual

    musicas = [
        musica for musica in os.listdir(pasta_musicas)
        if musica.lower().endswith((".mp3", ".wav", ".ogg"))
    ]

    if not musicas:
        raise FileNotFoundError(
            f"Nenhuma música (.mp3, .wav, .ogg) encontrada em: {pasta_musicas}"
        )

    #pesos vazio = sem dados ainda, todas ficam com o mesmo peso
    pesos = calcular_pesos(carregar_tempo(), carregar_curtidas())
    lista_pesos = [pesos.get(musica, PESO_PADRAO) for musica in musicas]

    musica_escolhida = random.choices(musicas, weights=lista_pesos)[0]
    musica_atual = musica_escolhida

    caminho_musica = os.path.join(pasta_musicas, musica_escolhida)
    pygame.mixer.music.load(caminho_musica)
    pygame.mixer.music.play()
    return musica_escolhida


def pausar():
    pygame.mixer.music.pause()


def retomar():
    pygame.mixer.music.unpause()


def pular():
    #antes do stop(), depois dele o tempo vira -1
    registrar_atual()
    pygame.mixer.music.stop()
    return tocar_musica()


def tempo_escutado():
    #milissegundos, -1 se não está tocando
    pos = pygame.mixer.music.get_pos()
    if pos < 0:
        return 0
    return pos / 1000


def carregar_tempo():
    if os.path.exists(arquivo_tempo):
        try:
            with open(arquivo_tempo, "r", encoding="utf-8") as arquivo:
                return json.load(arquivo)
        except json.JSONDecodeError:
            #arquivo vazio ou quebrado
            return {}
    return {}


def duracao_da(musica):
    arquivo = File(os.path.join(pasta_musicas, musica))
    return arquivo.info.length if arquivo and arquivo.info else 0


def registrar_tempo(musica, segundos):
    if not musica or segundos <= 0:
        return

    tempos = carregar_tempo()

    dados = tempos.get(musica, {"ouvido": 0})
    dados["ouvido"] = round(dados.get("ouvido", 0) + segundos, 1)
    dados["duracao"] = round(duracao_da(musica), 1)
    tempos[musica] = dados

    with open(arquivo_tempo, "w", encoding="utf-8") as arquivo:
        json.dump(tempos, arquivo, indent=4, ensure_ascii=False)


def registrar_atual():
    registrar_tempo(musica_atual, tempo_escutado())


def carregar_curtidas():
    if os.path.exists(arquivo_curtidas):
        try:
            with open(arquivo_curtidas, "r", encoding="utf-8") as arquivo:
                return json.load(arquivo)
        except json.JSONDecodeError:
            return []
    return []


def salvar_curtidas(musicas_curtidas):
    with open(arquivo_curtidas, "w", encoding="utf-8") as arquivo:
        json.dump(musicas_curtidas, arquivo, indent=4, ensure_ascii=False)


def curtir(musica):
    musicas_curtidas = carregar_curtidas()
    if musica not in musicas_curtidas:
        musicas_curtidas.append(musica)
        salvar_curtidas(musicas_curtidas)
        return True
    return False
