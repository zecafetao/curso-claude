"""Roda os evals do agente de relatórios e compara rodadas.

Solução de referência do módulo 5.1. As chamadas à API não foram executadas com uma chave real; o script
inteiro foi executado contra um servidor simulado, e os avaliadores por código foram testados.

Uso:
    python rodar_evals.py rodar base --conjunto desenvolvimento
    python rodar_evals.py rodar base --conjunto desenvolvimento --tipo leitura      # só o revisor, mais barato
    python rodar_evals.py rodar ajuste1 --conjunto desenvolvimento
    python rodar_evals.py comparar base ajuste1
    python rodar_evals.py rodar final --conjunto teste                                # uma vez, no fim

Cada rodada grava resultados/<rodada>/casos.jsonl (uma linha por caso) e resultados/<rodada>/resumo.json.
"""

import argparse
import asyncio
import csv
import json
import time
from pathlib import Path

import anthropic

import agente_relatorios as ag
import avaliadores as av
import claude_util as cu
import revisor as rv

PASTA_EVALS = Path("dados_n5/evals")
PASTA_RESULTADOS = Path("resultados")


def casos(conjunto, tipo):
    """Os casos da divisão pedida: desenvolvimento, teste ou todos."""
    with open(PASTA_EVALS / "divisao.csv", encoding="utf-8", newline="") as arquivo:
        linhas = list(csv.DictReader(arquivo, delimiter=";"))
    return [l["caso"] for l in linhas if l["tipo"] == tipo and conjunto in ("todos", l["conjunto"])]


async def rodar_exportacoes(nomes, rodada, cliente, cliente_sync, modelo, esforco, modelo_juiz, mostrar, usar_cache=True):
    saida = []
    for nome in nomes:
        pasta_caso = PASTA_EVALS / "exportacoes" / nome
        esperado = json.loads((pasta_caso / "esperado.json").read_text(encoding="utf-8"))
        pasta_saida = PASTA_RESULTADOS / rodada / nome
        resultado = await ag.executar(cliente, "mensal", pasta_caso, pasta_saida, esperado["mes"],
                                      esperado["mes_anterior"], modelo=modelo, esforco=esforco, usar_cache=usar_cache,
                                      mostrar=lambda t: None)
        notas = av.avaliar_exportacao(resultado, pasta_caso)
        total_juiz = cu.novo_total()
        leitura, criterios = (None, {})
        if notas["concluiu"]:
            leitura, criterios = av.avaliar_com_modelo(cliente_sync, esperado, resultado["titulos"],
                                                       resultado["achados"], modelo_juiz, total_juiz)
        linha = {"caso": nome, "tipo": "exportacao", "cenario": esperado["cenario"], **notas, "leitura": leitura,
                 "criterios": {c: v["nota"] for c, v in criterios.items()}, "custo_agente": resultado["custo_usd"],
                 "custo_juiz": round(total_juiz["custo"], 4), "voltas": resultado["voltas"],
                 "segundos": resultado["segundos"], "situacao": resultado["situacao"]}
        mostrar(f"  {nome} {esperado['cenario']:<15} concluiu={notas['concluiu']} números={notas['numeros']} "
                f"leitura={leitura} US$ {resultado['custo_usd']}")
        saida.append(linha)
    return saida


def rodar_leituras(nomes, cliente_sync, modelo, esforco, mostrar):
    todas = {json.loads(l)["id"]: json.loads(l) for l in open(PASTA_EVALS / "leituras.jsonl", encoding="utf-8")}
    saida = []
    for nome in nomes:
        caso, total = todas[nome], cu.novo_total()
        inicio = time.perf_counter()
        previstos = rv.revisar(cliente_sync, caso["resultados"], caso["achados"], modelo=modelo, esforco=esforco, total=total)
        nota = av.avaliar_leitura(previstos, caso["problemas_esperados"])
        saida.append({"caso": nome, "tipo": "leitura", **nota, "esperados": len(caso["problemas_esperados"]),
                      "custo": round(total["custo"], 4), "segundos": round(time.perf_counter() - inicio, 2)})
        mostrar(f"  {nome} exato={nota['exato']} faltas={nota['faltas']} alarmes={nota['alarmes_falsos']}")
    return saida


def resumir(linhas):
    """Métricas da rodada, separadas por tipo de caso."""
    resumo = {}
    exportacoes = [l for l in linhas if l["tipo"] == "exportacao"]
    if exportacoes:
        n = len(exportacoes)
        notas = [l["leitura"] for l in exportacoes if l["leitura"] is not None]
        concluidos = sum(l["concluiu"] for l in exportacoes)
        custo = sum(l["custo_agente"] for l in exportacoes)
        resumo["exportacoes"] = {
            "casos": n,
            "concluidos": concluidos,
            "numeros_corretos": sum(l["numeros"] for l in exportacoes),
            "estrutura_correta": sum(l["estrutura"] for l in exportacoes),
            "indicadores_corretos": sum(l["indicadores"] for l in exportacoes),
            "leitura_media": round(sum(notas) / len(notas), 2) if notas else None,
            "custo_total_usd": round(custo, 4),
            "custo_por_relatorio_concluido_usd": round(custo / concluidos, 4) if concluidos else None,
            "segundos_medios": round(sum(l["segundos"] for l in exportacoes) / n, 1),
        }
    leituras = [l for l in linhas if l["tipo"] == "leitura"]
    if leituras:
        esperados = sum(l["esperados"] for l in leituras)
        acertos = sum(len(l["acertos"]) for l in leituras)
        apontados = acertos + sum(len(l["alarmes_falsos"]) for l in leituras)
        resumo["leituras"] = {
            "casos": len(leituras),
            "exatos": sum(l["exato"] for l in leituras),
            "problemas_encontrados": f"{acertos} de {esperados}",
            "cobertura": round(acertos / esperados, 3) if esperados else None,
            "precisao": round(acertos / apontados, 3) if apontados else None,
            "alarmes_falsos": apontados - acertos,
            "custo_total_usd": round(sum(l["custo"] for l in leituras), 4),
        }
    return resumo


async def rodar(rodada, conjunto, tipos, modelo, esforco, modelo_juiz, cliente=None, cliente_sync=None, mostrar=print,
                usar_cache=True):
    cliente = cliente or anthropic.AsyncAnthropic()
    cliente_sync = cliente_sync or anthropic.Anthropic()
    pasta = PASTA_RESULTADOS / rodada
    pasta.mkdir(parents=True, exist_ok=True)
    linhas = []
    if "exportacao" in tipos:
        mostrar(f"Exportações ({conjunto}):")
        linhas += await rodar_exportacoes(casos(conjunto, "exportacao"), rodada, cliente, cliente_sync, modelo,
                                          esforco, modelo_juiz, mostrar, usar_cache)
    if "leitura" in tipos:
        mostrar(f"Leituras ({conjunto}):")
        linhas += rodar_leituras(casos(conjunto, "leitura"), cliente_sync, modelo, esforco, mostrar)
    with open(pasta / "casos.jsonl", "w", encoding="utf-8") as arquivo:
        for linha in linhas:
            arquivo.write(json.dumps(linha, ensure_ascii=False) + "\n")
    resumo = {"rodada": rodada, "conjunto": conjunto, "modelo": modelo, "esforco": esforco, "cache": usar_cache,
              **resumir(linhas)}
    (pasta / "resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    return resumo


def comparar(rodada_a, rodada_b):
    """Mostra lado a lado as métricas de duas rodadas e os casos que mudaram de resultado."""
    resumos = [json.loads((PASTA_RESULTADOS / r / "resumo.json").read_text(encoding="utf-8")) for r in (rodada_a, rodada_b)]
    for grupo in ("exportacoes", "leituras"):
        if grupo in resumos[0] and grupo in resumos[1]:
            print(f"\n{grupo}")
            for chave in resumos[0][grupo]:
                print(f"  {chave:<36} {str(resumos[0][grupo][chave]):>12} {str(resumos[1][grupo][chave]):>12}")
    casos_a, casos_b = ({json.loads(l)["caso"]: json.loads(l) for l in open(PASTA_RESULTADOS / r / "casos.jsonl", encoding="utf-8")}
                        for r in (rodada_a, rodada_b))
    print("\nCasos que mudaram:")
    for nome in sorted(set(casos_a) & set(casos_b)):
        a, b = casos_a[nome], casos_b[nome]
        antes = a.get("exato", a.get("leitura"))
        depois = b.get("exato", b.get("leitura"))
        if antes != depois:
            print(f"  {nome}: {antes} -> {depois}")


def principal():
    parser = argparse.ArgumentParser(description="Evals do agente de relatórios")
    sub = parser.add_subparsers(dest="comando", required=True)
    r = sub.add_parser("rodar")
    r.add_argument("rodada")
    r.add_argument("--conjunto", choices=["desenvolvimento", "teste", "todos"], default="desenvolvimento")
    r.add_argument("--tipo", choices=["exportacao", "leitura", "ambos"], default="ambos")
    r.add_argument("--modelo", default=cu.MODELO)
    r.add_argument("--esforco", default="medium")
    r.add_argument("--modelo-juiz", default=cu.MODELO)
    r.add_argument("--sem-cache", action="store_true", help="desliga o cache, para medir o ganho dele")
    c = sub.add_parser("comparar")
    c.add_argument("rodada_a")
    c.add_argument("rodada_b")
    args = parser.parse_args()
    if args.comando == "comparar":
        comparar(args.rodada_a, args.rodada_b)
        return
    tipos = ["exportacao", "leitura"] if args.tipo == "ambos" else [args.tipo]
    resumo = asyncio.run(rodar(args.rodada, args.conjunto, tipos, args.modelo, args.esforco, args.modelo_juiz,
                               usar_cache=not args.sem_cache))
    print(json.dumps(resumo, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    principal()
