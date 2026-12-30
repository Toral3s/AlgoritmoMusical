from pathlib import Path

#pasta do projeto, em qualquer PC
BASE = Path(__file__).resolve().parent

pasta_musicas = BASE / "musica"
arquivo_curtidas = BASE / "arquivo.json"
arquivo_tempo = BASE / "tempo_escutado.json"

pasta_musicas.mkdir(exist_ok=True)
