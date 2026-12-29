"""Recalcula os sete indicadores mensais e confere a saída do notebook."""

import json
from decimal import Decimal, ROUND_HALF_UP
from math import isfinite
from pathlib import Path

import pandas as pd


def em_centavos(valor):
    return int((Decimal(str(valor)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def ler_com_pandas(caminho):
    campos = ["id", "data", "cliente_id", "tipo", "valor"]
    try:
        dados = pd.read_csv(caminho, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    except pd.errors.EmptyDataError:
        dados = pd.DataFrame(columns=campos)
    dados = dados.reindex(columns=campos, fill_value="")
    for coluna in campos:
        dados[coluna] = dados[coluna].str.strip()

    datas = pd.to_datetime(dados["data"], format="%Y-%m-%d", errors="coerce")
    valores = pd.to_numeric(dados["valor"], errors="coerce")
    valido = (
        dados["id"].str.fullmatch(r"[0-9]+")
        & dados["cliente_id"].ne("")
        & dados["data"].str.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
        & datas.notna()
        & dados["tipo"].isin(["credito", "debito"])
        & valores.gt(0)
        & valores.map(isfinite)
    )
    limpos = dados.loc[valido].copy()
    limpos["id"] = limpos["id"].map(int)
    limpos["mes"] = datas.loc[valido].dt.strftime("%Y-%m")
    limpos["centavos"] = valores.loc[valido].map(em_centavos)
    limpos = limpos[limpos["centavos"] > 0].drop_duplicates("id", keep="first")
    return limpos, len(dados) - len(limpos)


def resumir_com_pandas(dados):
    credito = dados["tipo"].eq("credito")
    dados = dados.assign(
        entrada=dados["centavos"].where(credito, 0),
        saida=dados["centavos"].where(~credito, 0),
    )
    grupos = dados.groupby("mes").agg(
        quantidade=("id", "size"),
        total_credito=("entrada", "sum"),
        total_debito=("saida", "sum"),
        total=("centavos", "sum"),
        maior_valor=("centavos", "max"),
        menor_valor=("centavos", "min"),
    )
    grupos["saldo"] = grupos["total_credito"] - grupos["total_debito"]
    # Arredondamento de meio centavo para cima, com divisão inteira.
    n = grupos["quantidade"]
    grupos["media"] = (2 * grupos.pop("total") + n) // (2 * n)
    for coluna in grupos.columns.drop("quantidade"):
        grupos[coluna] = grupos[coluna] / 100
    return grupos.to_dict(orient="index")


def conferir_relatorio(csv="transacoes.csv", arquivo="relatorio.json"):
    referencia = json.loads(Path(arquivo).read_text(encoding="utf-8"))
    dados, descartadas = ler_com_pandas(csv)
    resumo = resumir_com_pandas(dados)
    if (len(dados), descartadas) != (
        referencia["total_transacoes_validas"], referencia["total_transacoes_invalidas"]
    ):
        raise ValueError("As contagens de linhas válidas ou inválidas divergem.")
    esperado = referencia["resumo_mensal"]
    for mes in sorted(set(resumo) | set(esperado)):
        if resumo.get(mes) != esperado.get(mes):
            raise ValueError(f"Divergência em {mes}: pandas={resumo.get(mes)}, JSON={esperado.get(mes)}")
    print(f"Conferência concluída • {len(dados)} válidas e {descartadas} inválidas")
    print(f"Os sete indicadores coincidem nos {len(resumo)} meses.")
    return pd.DataFrame.from_dict(resumo, orient="index").rename_axis("mês")


if __name__ == "__main__":
    try:
        print(conferir_relatorio().to_string())
    except FileNotFoundError as erro:
        raise SystemExit(f"Falta {erro.filename}. Execute primeiro o notebook na pasta do projeto.")
