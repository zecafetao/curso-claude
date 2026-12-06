"""Resumo de operação do agente a partir do rastreio: o que aconteceu no período, por situação, pessoa e versão.

Solução de referência do módulo 5.4. Executado e testado. Não chama nenhuma API.

Uso:
    python resumo_operacao.py registros_app/rastreio.jsonl
    python resumo_operacao.py registros_app/rastreio.jsonl 2026-12      # só um mês

Responde às perguntas de quem mantém a ferramenta: quantos relatórios saíram, quantos falharam e por quê,
quanto custaram, quanto demoraram, com que modelo e com que versão das instruções.
"""

import sys
from collections import Counter, defaultdict

import rastreio as rt


def execucoes(eventos, mes=None):
    """Junta os eventos de cada execução: início, voltas, ferramentas, alertas e fim."""
    juntas = defaultdict(lambda: {"inicio": {}, "fim": {}, "alertas": 0, "erros_de_ferramenta": 0, "erro": None})
    for evento in eventos:
        if mes and not evento["momento"].startswith(mes):
            continue
        e = juntas[evento["execucao"]]
        if evento["tipo"] == "inicio":
            e["inicio"] = evento
        elif evento["tipo"] == "fim":
            e["fim"] = evento
        elif evento["tipo"] == "alerta":
            e["alertas"] += 1
        elif evento["tipo"] == "ferramenta" and evento.get("erro"):
            e["erros_de_ferramenta"] += 1
        elif evento["tipo"] == "erro":
            e["erro"] = evento.get("classe")
    return list(juntas.values())


def resumo(lista):
    situacoes = Counter(e["fim"].get("situacao") or (f"erro: {e['erro']}" if e["erro"] else "sem fim") for e in lista)
    concluidas = [e for e in lista if e["fim"].get("situacao") == "concluido"]
    tempos = sorted(e["fim"]["segundos"] for e in concluidas)
    custo = sum(e["fim"].get("custo_usd", 0) for e in lista)
    por_pessoa = Counter(e["inicio"].get("pessoa", "sem nome") for e in lista)
    por_versao = Counter((e["inicio"].get("modelo"), e["inicio"].get("instrucoes")) for e in lista)
    return {
        "execucoes": len(lista),
        "situacoes": dict(situacoes),
        "taxa_de_conclusao": round(len(concluidas) / len(lista), 3) if lista else None,
        "custo_total_usd": round(custo, 4),
        "custo_por_relatorio_concluido_usd": round(custo / len(concluidas), 4) if concluidas else None,
        "segundos_mediana": tempos[len(tempos) // 2] if tempos else None,
        "segundos_maximo": tempos[-1] if tempos else None,
        "execucoes_com_alerta": sum(1 for e in lista if e["alertas"]),
        "execucoes_com_erro_de_ferramenta": sum(1 for e in lista if e["erros_de_ferramenta"]),
        "por_pessoa": dict(por_pessoa),
        "por_modelo_e_versao": {f"{m} · {v}": n for (m, v), n in por_versao.items()},
    }


if __name__ == "__main__":
    import json
    mes = sys.argv[2] if len(sys.argv) > 2 else None
    print(json.dumps(resumo(execucoes(rt.ler(sys.argv[1]), mes)), ensure_ascii=False, indent=2))
