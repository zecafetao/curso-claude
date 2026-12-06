"""Gera o rascunho do relatório mensal sem ninguém pedir, para rodar por agendamento no início do mês.

Solução de referência do projeto final do Nível 5. Executado e testado contra o servidor simulado da API.
Não foi executado com uma chave real.

Uso:
    python relatorio_agendado.py pasta_de_entrada pasta_de_saida            # mês anterior ao de hoje
    python relatorio_agendado.py pasta_de_entrada pasta_de_saida 2026-10    # um mês escolhido

A pasta de entrada recebe as exportações de desempenho por disparo, com qualquer nome: o script descobre o mês
de cada uma pela coluna data_envio. O resultado vai para pasta_de_saida/AAAA-MM/, com um arquivo LEIA_ANTES.txt
que diz a situação, o custo e o que conferir. Se faltar uma exportação, o LEIA_ANTES.txt diz qual, e nada é gasto.

Para agendar no Windows, use um .bat como o do módulo 4.5, que chame este script no dia 2 de cada mês.
"""

import asyncio
import shutil
import sys
from datetime import date
from pathlib import Path

import agente_relatorios as ag
import apresentacao as ap
import provedores as pv
import rastreio as rt
import validar_entrada as ve


TIPOS_LEGIVEIS = {
    "numero_sem_fonte": "número sem fonte",
    "causalidade_indevida": "causa afirmada como fato",
    "projecao": "projeção",
    "base_pequena": "conclusão sobre base pequena",
    "passo_desconectado": "próximo passo desconectado do fato",
}


def mes_padrao(hoje=None):
    """O mês anterior ao de hoje: no dia 2 de novembro, o relatório é o de outubro."""
    return ve.mes_anterior((hoje or date.today()).strftime("%Y-%m"))


def encontrar_exportacoes(pasta):
    """Lê todos os CSV da pasta e devolve {mês: caminho} e a lista de problemas."""
    por_mes, problemas = {}, []
    for caminho in sorted(Path(pasta).glob("*.csv")):
        _, mes, encontrados = ve.ler_exportacao_email(caminho.name, caminho.read_bytes())
        problemas += encontrados
        if mes:
            por_mes[mes] = caminho
    return por_mes, problemas


def escrever_aviso(pasta, linhas):
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "LEIA_ANTES.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")


async def gerar(pasta_entrada, pasta_saida, mes=None, cliente=None, cliente_revisor=None, mostrar=print):
    mes = mes or mes_padrao()
    anterior = ve.mes_anterior(mes)
    destino = Path(pasta_saida) / mes
    por_mes, problemas = encontrar_exportacoes(pasta_entrada)
    faltando = [m for m in (mes, anterior) if m not in por_mes]
    if faltando:
        escrever_aviso(destino, [f"Rascunho de {ap.nome_do_mes(mes)} NÃO gerado.",
                                 f"Faltam as exportações de: {', '.join(ap.nome_do_mes(m) for m in faltando)}.",
                                 *problemas,
                                 f"Coloque as exportações em {pasta_entrada} e rode de novo."])
        return {"situacao": "sem_exportacao", "faltando": faltando}

    trabalho = destino / "_entrada"
    trabalho.mkdir(parents=True, exist_ok=True)
    for m in (mes, anterior):
        shutil.copy(por_mes[m], trabalho / f"desempenho_email_{ag.nome_arquivo(m)}.csv")
    opcoes = pv.opcoes_do_provedor()
    rastreio = rt.Rastreio(Path(pasta_saida) / "rastreio.jsonl", pessoa="agendado")
    resultado = await ag.executar(cliente or pv.criar_cliente(assincrono=True), "mensal", trabalho, destino, mes, anterior,
                                  modelo=opcoes["modelo"], usar_plano_b=opcoes["usar_plano_b"], rastreio=rastreio,
                                  cliente_revisor=cliente_revisor, mostrar=mostrar)
    shutil.rmtree(trabalho, ignore_errors=True)
    custo = f"{resultado['custo_usd']:.2f}".replace(".", ",")
    if resultado["situacao"] == "concluido":
        linhas = [f"Rascunho de {ap.nome_do_mes(mes)} gerado, comparado com {ap.nome_do_mes(anterior)}.",
                  f"Custo: US$ {custo}.",
                  "Antes de enviar ao cliente: confira os números pela conferencia.csv e leia os três achados.",
                  ""]
        if resultado.get("revisao"):
            linhas += ["Pontos apontados pela revisão da interpretação:"]
            linhas += [f"- {p['explicacao']}" if not p["achado"] else
                       f"- Achado {p['achado']}, {TIPOS_LEGIVEIS.get(p['tipo'], p['tipo'])}: {p['explicacao']}"
                       for p in resultado["revisao"]]
            linhas += [""]
        linhas += ["O que o agente diz sobre o rascunho:", resultado["texto_final"] or "(sem texto)"]
    else:
        linhas = [f"Rascunho de {ap.nome_do_mes(mes)} NÃO gerado. Situação: {resultado['situacao']}.",
                  f"Custo da tentativa: US$ {custo}.",
                  "Avise a pessoa responsável pela ferramenta. O rastreio da execução está em rastreio.jsonl."]
    escrever_aviso(destino, linhas)
    return resultado


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        print("Uso: python relatorio_agendado.py pasta_de_entrada pasta_de_saida [AAAA-MM]")
        sys.exit(1)
    resultado = asyncio.run(gerar(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) == 4 else None,
                                  cliente_revisor=pv.criar_cliente()))
    sys.exit(0 if resultado["situacao"] == "concluido" else 1)
