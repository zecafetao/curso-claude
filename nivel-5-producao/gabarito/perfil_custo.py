"""Perfil de tokens e de custo das execuções do agente, a partir do rastreio.

Solução de referência do módulo 5.2. Executado e testado. Não chama nenhuma API.

Uso:
    python perfil_custo.py saida/rastreio.jsonl
    python perfil_custo.py resultados/base resultados/ajuste1      # compara duas rodadas dos evals

Para cada execução, separa o custo em quatro partes: entrada sem cache, gravação no cache, leitura do cache e
saída. É a pergunta de partida de qualquer redução de custo: onde está o dinheiro?
"""

import sys
from pathlib import Path

import claude_util as cu
import rastreio as rt


def custo_das_partes(volta):
    """Custo de uma volta, separado por parte, com os preços do claude_util."""
    preco = cu.preco_do_modelo(volta["modelo"])
    return {
        "entrada": volta["entrada"] * preco["entrada"] / 1e6,
        "gravacao_cache": volta["cache_escrita"] * preco["entrada"] * cu.FATOR_ESCRITA_5MIN / 1e6,
        "leitura_cache": volta["cache_leitura"] * preco["leitura_cache"] / 1e6,
        "saida": volta["saida"] * preco["saida"] / 1e6,
    }


def perfil(eventos):
    """Uma linha por execução: voltas, tokens, custo por parte, tempo de modelo e de ferramentas."""
    execucoes = {}
    for evento in eventos:
        e = execucoes.setdefault(evento["execucao"], {"voltas": 0, "entrada": 0, "cache_escrita": 0,
                                                       "cache_leitura": 0, "saida": 0, "segundos_voltas": 0.0,
                                                       "segundos_ferramentas": 0.0, "situacao": None,
                                                       "partes": {"entrada": 0.0, "gravacao_cache": 0.0,
                                                                  "leitura_cache": 0.0, "saida": 0.0}})
        if evento["tipo"] == "volta":
            e["voltas"] += 1
            for chave in ("entrada", "cache_escrita", "cache_leitura", "saida"):
                e[chave] += evento[chave]
            e["segundos_voltas"] += evento["segundos"]
            for parte, valor in custo_das_partes(evento).items():
                e["partes"][parte] += valor
        elif evento["tipo"] == "ferramenta":
            e["segundos_ferramentas"] += evento["segundos"]
        elif evento["tipo"] == "fim":
            e["situacao"] = evento["situacao"]
    for e in execucoes.values():
        e["custo"] = sum(e["partes"].values())
        tokens_de_entrada = e["entrada"] + e["cache_escrita"] + e["cache_leitura"]
        e["aproveitamento_do_cache"] = round(e["cache_leitura"] / tokens_de_entrada, 3) if tokens_de_entrada else 0.0
    return execucoes


def resumo(execucoes):
    """Médias por execução concluída e alertas do que olhar primeiro."""
    concluidas = [e for e in execucoes.values() if e["situacao"] == "concluido"]
    todas = list(execucoes.values())
    custo_total = sum(e["custo"] for e in todas)
    partes = {p: sum(e["partes"][p] for e in todas) for p in ("entrada", "gravacao_cache", "leitura_cache", "saida")}
    linhas = {
        "execucoes": len(todas),
        "concluidas": len(concluidas),
        "custo_por_relatorio_concluido": round(custo_total / len(concluidas), 4) if concluidas else None,
        "voltas_medias": round(sum(e["voltas"] for e in todas) / len(todas), 1) if todas else 0,
        "aproveitamento_medio_do_cache": round(sum(e["aproveitamento_do_cache"] for e in todas) / len(todas), 3) if todas else 0,
        "participacao_no_custo": {p: round(v / custo_total, 3) if custo_total else 0 for p, v in partes.items()},
        "segundos_de_modelo_por_execucao": round(sum(e["segundos_voltas"] - e["segundos_ferramentas"] for e in todas) / len(todas), 1) if todas else 0,
    }
    alertas = []
    if todas and linhas["aproveitamento_medio_do_cache"] < 0.3:
        alertas.append("Pouca leitura de cache: confira a marca de cache e se as instruções mudam entre voltas.")
    if todas and linhas["participacao_no_custo"]["saida"] > 0.5:
        alertas.append("A saída é mais da metade do custo: teste esforço menor e respostas finais mais curtas.")
    if todas and linhas["voltas_medias"] > 8:
        alertas.append("Muitas voltas por relatório: veja se o agente consulta as ferramentas uma a uma.")
    if len(concluidas) < len(todas):
        alertas.append("Execuções sem relatório entram no custo: o custo por relatório concluído conta as falhas.")
    linhas["alertas"] = alertas
    return linhas


def eventos_de(caminho):
    caminho = Path(caminho)
    arquivos = [caminho] if caminho.is_file() else sorted(caminho.rglob("rastreio.jsonl"))
    return [evento for arquivo in arquivos for evento in rt.ler(arquivo)]


if __name__ == "__main__":
    import json
    for caminho in sys.argv[1:]:
        print(f"\n{caminho}")
        print(json.dumps(resumo(perfil(eventos_de(caminho))), ensure_ascii=False, indent=2))
