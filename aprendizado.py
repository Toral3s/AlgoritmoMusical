import pandas as pd
from sklearn.tree import DecisionTreeClassifier

#chance mínima de qualquer música tocar
PISO = 0.1


#devolve {musica: peso}, ou {} se ainda faltam dados
def calcular_pesos(tempos, curtidas):
    if not tempos:
        return {}

    #uma linha por música
    df = pd.DataFrame.from_dict(tempos, orient="index")
    df = df[df["duracao"] > 0].copy()

    #fração ouvida: música longa não ganha só por ser longa
    df["fracao"] = df["ouvido"] / df["duracao"]

    #1 se a música foi curtida
    df["curtida"] = df.index.isin(curtidas).astype(int)

    #precisa de curtidas e não curtidas para comparar
    if df["curtida"].nunique() < 2:
        return {}

    X = df[["fracao"]]
    y = df["curtida"]

    modelo = DecisionTreeClassifier(max_depth=1, random_state=42)
    modelo.fit(X, y)

    #probabilidade de curtir vira peso
    df["probabilidade"] = modelo.predict_proba(X)[:, 1]
    df["peso"] = PISO + (1 - PISO) * df["probabilidade"]

    return df["peso"].to_dict()


#roda só ao abrir este arquivo direto
if __name__ == "__main__":
    import json

    from config import arquivo_curtidas, arquivo_tempo

    with open(arquivo_tempo, "r", encoding="utf-8") as arquivo:
        tempos = json.load(arquivo)

    with open(arquivo_curtidas, "r", encoding="utf-8") as arquivo:
        curtidas = json.load(arquivo)

    print(calcular_pesos(tempos, curtidas))
