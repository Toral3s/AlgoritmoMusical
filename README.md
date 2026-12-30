# Estudo de algoritmo musical com Machine Learning

Player de música em Python que **aprende o seu gosto**. Quanto mais você ouve e curte uma música, mais ela aparece. Pulou logo no começo, aparece menos.

Projeto de estudo que junta interface gráfica (Tkinter), áudio (pygame) e machine learning (árvore de decisão com scikit-learn).

## Como funciona

1. **Registra o que você faz.** Para cada música, o player grava quanto tempo você realmente ouviu (o tempo parado no pause não conta) e a duração dela.
2. **Calcula a fração ouvida** (`tempo ouvido / duração`). Assim uma música de 8 minutos não ganha de uma de 2 só por ser maior.
3. **Treina uma árvore de decisão** (`DecisionTreeClassifier`) relacionando a fração ouvida com as músicas que você curtiu. O resultado é a probabilidade de você curtir cada música.
4. **Transforma a probabilidade em peso** (com um piso mínimo, para nenhuma música sumir de vez) e sorteia a próxima com `random.choices`. Músicas que nunca tocaram recebem um peso padrão.

O modelo é retreinado a cada troca de música. Enquanto não houver pelo menos uma música curtida e uma não curtida, o player toca em ordem aleatória.

## Estrutura

```
AlgoritmoMusical/
├── main.py            # interface gráfica (rode este arquivo)
├── reproducao.py      # tocar, pausar, pular, curtidas e registro de tempo
├── aprendizado.py     # o modelo: calcula o peso de cada música
├── config.py          # caminhos do projeto
├── requirements.txt   # dependências
└── musica/            # coloque seus MP3 aqui (não vai para o GitHub)
```

Os arquivos `arquivo.json` (curtidas) e `tempo_escutado.json` (histórico) são criados automaticamente no primeiro uso.

## Instalação

Requer Python 3.10 ou superior.

```bash
git clone https://github.com/SEU-USUARIO/AlgoritmoMusical.git
cd AlgoritmoMusical
pip install -r requirements.txt
```

Coloque seus arquivos `.mp3`, `.wav` ou `.ogg` dentro da pasta `musica/` (ela é criada na primeira execução, ou crie você mesmo).

## Uso

```bash
python main.py
```

| Controle | Ação |
|---|---|
| ♡ | Curtir a música |
| ⏸ / ▶ | Pausar / retomar (atalho: espaço) |
| ⏭ | Pular (atalho: L) |

A capa, o título e o artista são lidos das tags do MP3, quando existirem.

## Limitações

- Com poucas músicas ouvidas, o modelo ainda não tem dados para aprender muita coisa.
- A árvore é bem simples (profundidade 1) e usa só a fração ouvida como característica.
- Ainda não existe a opção de descurtir.
- Interface pensada para Windows (fontes Segoe UI).

## Tecnologias

Python · Tkinter · pygame · mutagen · pandas · scikit-learn · Pillow
