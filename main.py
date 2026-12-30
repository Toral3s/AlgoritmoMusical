import io
import os
import tkinter as tk
from tkinter import ttk

import pygame
from mutagen import File

import reproducao

#sem Pillow o player funciona, só não mostra a capa
try:
    from PIL import Image, ImageTk
    TEM_PILLOW = True
except ImportError:
    TEM_PILLOW = False

pasta_musicas = reproducao.pasta_musicas

fundo = "#11121A"
painel = "#242333"
painel_hover = "#32304A"
fundo_capa = "#39304F"
roxo = "#A78BFA"
roxo_hover = "#8B5CF6"
rosa = "#F472B6"
branco = "#FFFFFF"
cinza = "#A6A3B5"

fonte_icones = ("Segoe UI Symbol", 22)
fonte_titulo = ("Segoe UI", 16, "bold")

TAMANHO_CAPA = 240

pygame.init()

janela = tk.Tk()
janela.title("Sonora - Player Musical")
janela.geometry("520x680")
janela.configure(bg=fundo)
janela.resizable(False, False)

pausado = tk.BooleanVar(value=False)
duracao = 0
atualizando = True

#nome real do arquivo, o texto da tela pode ser o título da tag
arquivo_atual = None

cabecalho = tk.Frame(janela, bg=fundo)
cabecalho.pack(fill="x", padx=30, pady=15)

tk.Label(
    cabecalho,
    text="♫  SONORA",
    font=("Segoe UI Symbol", 20, "bold"),
    fg=roxo,
    bg=fundo
).pack(side="left")

tk.Label(
    cabecalho,
    text="PLAYER",
    font=("Segoe UI", 9, "bold"),
    fg="#86EFAC",
    bg="#20352D",
    padx=12,
    pady=6
).pack(side="right")

painel_musica = tk.Frame(janela, bg=painel)
painel_musica.pack(fill="both", expand=True, padx=25, pady=5)

#moldura em pixels, o label dentro preenche
moldura_capa = tk.Frame(
    painel_musica,
    width=TAMANHO_CAPA,
    height=TAMANHO_CAPA,
    bg=fundo_capa
)
moldura_capa.pack(pady=(24, 16))
moldura_capa.pack_propagate(False)

capa = tk.Label(
    moldura_capa,
    text="♫",
    font=("Segoe UI Symbol", 70),
    fg="#D8C6FF",
    bg=fundo_capa
)
capa.pack(fill="both", expand=True)

nome_musica = tk.Label(
    painel_musica,
    text="Carregando música...",
    font=fonte_titulo,
    fg=branco,
    bg=painel,
    wraplength=420,
    justify="center",
    height=2
)
nome_musica.pack(pady=(0, 2))

artista = tk.Label(
    painel_musica,
    text="",
    font=("Segoe UI", 10),
    fg=cinza,
    bg=painel
)
artista.pack()

estilo = ttk.Style()
estilo.theme_use("clam")
estilo.configure(
    "Sonora.Horizontal.TProgressbar",
    troughcolor="#454052",
    background=roxo,
    bordercolor=painel,
    lightcolor=roxo,
    darkcolor=roxo,
    thickness=6
)

progresso = ttk.Progressbar(
    painel_musica,
    orient="horizontal",
    length=400,
    mode="determinate",
    maximum=100,
    style="Sonora.Horizontal.TProgressbar"
)
progresso.pack(padx=25, pady=(18, 6), fill="x")

tempo = tk.Frame(painel_musica, bg=painel)
tempo.pack(fill="x", padx=25)

tempo_atual = tk.Label(
    tempo,
    text="0:00",
    font=("Segoe UI", 9),
    fg=cinza,
    bg=painel
)
tempo_atual.pack(side="left")

tempo_total = tk.Label(
    tempo,
    text="0:00",
    font=("Segoe UI", 9),
    fg=cinza,
    bg=painel
)
tempo_total.pack(side="right")


def formatar_tempo(segundos):
    minutos = int(segundos // 60)
    segundos = int(segundos % 60)
    return f"{minutos}:{segundos:02d}"


def limpar_nome(arquivo):
    return os.path.splitext(arquivo)[0]


#capa embutida no MP3, ou None se não tiver
def ler_capa(caminho):
    if not TEM_PILLOW:
        return None
    try:
        arquivo = File(caminho)
        if arquivo is None or not arquivo.tags:
            return None
        for chave in arquivo.tags.keys():
            if chave.startswith("APIC"):
                dados = arquivo.tags[chave].data
                imagem = Image.open(io.BytesIO(dados)).convert("RGB")
                imagem = imagem.resize((TAMANHO_CAPA, TAMANHO_CAPA))
                return ImageTk.PhotoImage(imagem)
    except Exception:
        return None
    return None


def desenhar_like():
    curtida = arquivo_atual in reproducao.carregar_curtidas()
    botao_like.config(
        text="♥" if curtida else "♡",
        fg=rosa if curtida else roxo
    )


def atualizar_musica(musica=None):
    global duracao, arquivo_atual

    if musica is None:
        musica = reproducao.tocar_musica()

    arquivo_atual = musica
    caminho = os.path.join(pasta_musicas, musica)

    #easy=True dá nomes simples às tags: "title", "artist"
    info = File(caminho, easy=True)
    duracao = info.info.length if info and info.info else 0

    titulo = info.get("title", [None])[0] if info else None
    nome_artista = info.get("artist", [None])[0] if info else None

    nome_musica.config(text=titulo or limpar_nome(musica))
    artista.config(text=nome_artista or "Artista desconhecido")

    foto = ler_capa(caminho)
    if foto:
        capa.config(image=foto, text="")
        #sem guardar a referência, o Python apaga a imagem
        capa.imagem = foto
    else:
        capa.config(image="", text="♫")
        capa.imagem = None

    progresso["value"] = 0
    tempo_atual.config(text="0:00")
    tempo_total.config(text=formatar_tempo(duracao))

    pausado.set(False)
    botao_pause.config(text="⏸")

    desenhar_like()


def atualizar_progresso():
    if pygame.mixer.music.get_busy() and not pausado.get():
        posicao = pygame.mixer.music.get_pos() / 1000

        tempo_atual.config(text=formatar_tempo(posicao))

        if duracao > 0:
            porcentagem = min((posicao / duracao) * 100, 100)
            progresso["value"] = porcentagem

    elif not pausado.get():
        #a música acabou: registra ela inteira e toca a próxima
        reproducao.registrar_tempo(reproducao.musica_atual, duracao)
        atualizar_musica()

    if atualizando:
        janela.after(500, atualizar_progresso)


def curtir_visual():
    reproducao.curtir(arquivo_atual)
    desenhar_like()


def alternar_pause():
    if pausado.get():
        reproducao.retomar()
    else:
        reproducao.pausar()

    pausado.set(not pausado.get())
    botao_pause.config(text="▶" if pausado.get() else "⏸")


def aplicar_hover(botao, cor_normal, cor_hover):
    botao.bind("<Enter>", lambda evento: botao.config(bg=cor_hover))
    botao.bind("<Leave>", lambda evento: botao.config(bg=cor_normal))


controles = tk.Frame(painel_musica, bg=painel)
controles.pack(pady=18)

#takefocus=0 evita o espaço disparar o botão duas vezes
botao_like = tk.Button(
    controles,
    text="♡",
    font=fonte_icones,
    fg=roxo,
    bg=painel,
    activebackground=painel_hover,
    activeforeground=rosa,
    relief="flat",
    bd=0,
    width=3,
    command=curtir_visual,
    cursor="hand2",
    takefocus=0
)
botao_like.pack(side="left", padx=14)
aplicar_hover(botao_like, painel, painel_hover)

botao_pause = tk.Button(
    controles,
    text="⏸",
    font=fonte_icones,
    fg=branco,
    bg=roxo,
    activebackground=roxo_hover,
    activeforeground=branco,
    relief="flat",
    bd=0,
    width=4,
    command=alternar_pause,
    cursor="hand2",
    takefocus=0
)
botao_pause.pack(side="left", padx=14)
aplicar_hover(botao_pause, roxo, roxo_hover)

botao_pular = tk.Button(
    controles,
    text="⏭",
    font=fonte_icones,
    fg=branco,
    bg=painel,
    activebackground=painel_hover,
    activeforeground=branco,
    relief="flat",
    bd=0,
    width=3,
    command=lambda: atualizar_musica(reproducao.pular()),
    cursor="hand2",
    takefocus=0
)
botao_pular.pack(side="left", padx=14)
aplicar_hover(botao_pular, painel, painel_hover)

janela.bind("<space>", lambda evento: botao_pause.invoke())
janela.bind("<l>", lambda evento: botao_pular.invoke())
janela.bind("<L>", lambda evento: botao_pular.invoke())

tk.Label(
    janela,
    text="SUA MÚSICA, SEU ALGORITMO.",
    font=("Segoe UI", 9),
    fg=cinza,
    bg=fundo
).pack(pady=10)


def fechar():
    global atualizando

    atualizando = False
    #antes do stop(), senão o tempo da música atual se perde
    reproducao.registrar_atual()
    pygame.mixer.music.stop()
    pygame.quit()
    janela.destroy()


janela.protocol("WM_DELETE_WINDOW", fechar)

atualizar_musica()
atualizar_progresso()

janela.mainloop()
