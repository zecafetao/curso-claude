"""Avaliadores dos evals do agente de relatórios: por código e por modelo.

Solução de referência do módulo 5.1. Os avaliadores por código foram executados e testados; o avaliador por
modelo foi executado contra um servidor simulado.

Conjunto de exportações (o agente inteiro, um caso por par de meses):
    concluiu        o agente montou a apresentação
    numeros         todo número escrito na apresentação existe nos resultados das ferramentas do caso
    estrutura       8 slides, rodapé, três achados com próximo passo, lista de conferência com 30 linhas ou mais
    indicadores     os indicadores do mês, do gabarito do caso, aparecem na apresentação
    leitura         nota do avaliador por modelo, de 0 a 4, pelos quatro critérios da rubrica

Conjunto de leituras (só o revisor):
    os problemas apontados são comparados, por achado e tipo, com os problemas esperados.
"""

import json
import tempfile
from pathlib import Path

from pptx import Presentation

import apresentacao as ap
import claude_util as cu
import indicadores as ind
import montar_banco as mb
import relatorio_mensal as rm
import verificar_numeros as vn

# ---------------- por código ----------------


def textos_dos_slides(caminho):
    slides = []
    for slide in Presentation(caminho).slides:
        partes = []
        for forma in slide.shapes:
            if forma.has_text_frame:
                partes.append(forma.text_frame.text)
            if forma.has_table:
                partes += [celula.text for linha in forma.table.rows for celula in linha.cells]
        slides.append(partes)
    return slides


def referencias_do_caso(pasta_caso, mes, mes_anterior):
    """Monta o banco do caso em uma pasta temporária e devolve as referências numéricas."""
    with tempfile.TemporaryDirectory() as temporaria:
        banco = Path(temporaria) / "campanha.db"
        mb.montar(pasta_caso, banco, so_email=True)
        ind.usar_banco(banco)
        return ap.referencias("mensal", mes, mes_anterior)


def avaliar_exportacao(resultado, pasta_caso):
    """Notas por código de uma execução do agente em um caso do conjunto de exportações."""
    esperado = json.loads((Path(pasta_caso) / "esperado.json").read_text(encoding="utf-8"))
    notas = {"concluiu": False, "numeros": False, "estrutura": False, "indicadores": False, "detalhes": []}
    pptx = next((Path(a) for a in resultado.get("arquivos") or [] if a.endswith(".pptx")), None)
    if resultado.get("situacao") != "concluido" or pptx is None or not pptx.exists():
        notas["detalhes"].append(f"situação {resultado.get('situacao')}")
        return notas
    notas["concluiu"] = True
    slides = textos_dos_slides(pptx)
    tudo = "\n".join("\n".join(partes) for partes in slides)

    refs = referencias_do_caso(pasta_caso, esperado["mes"], esperado["mes_anterior"])
    sem_fonte = vn.verificar(tudo, refs)["sem_fonte"]
    notas["numeros"] = not sem_fonte
    notas["detalhes"] += [f"sem fonte: {item['numero']}" for item in sem_fonte]

    rodape = all(any(p.startswith("Agência Modelo ·") for p in partes) for partes in slides[1:])
    achados = resultado.get("achados") or []
    passos = all(a.get("proximo_passo", "").strip() for a in achados)
    conferencia = pptx.with_name("conferencia.csv")
    linhas = len(conferencia.read_text(encoding="utf-8").splitlines()) - 1 if conferencia.exists() else 0
    notas["estrutura"] = len(slides) == 8 and rodape and len(achados) == 3 and passos and linhas >= 30
    if not notas["estrutura"]:
        notas["detalhes"].append(f"estrutura: {len(slides)} slides, rodapé {rodape}, {len(achados)} achados, {linhas} linhas")

    g = esperado["indicadores"]
    obrigatorios = [rm.numero(g["enviadas"]), rm.percentual(g["taxa_entrega"]), rm.percentual(g["taxa_abertura"]),
                    rm.percentual(g["taxa_clique"])]
    faltando = [o for o in obrigatorios if o not in tudo]
    notas["indicadores"] = not faltando
    notas["detalhes"] += [f"indicador ausente: {f}" for f in faltando]
    return notas


def avaliar_leitura(problemas_previstos, problemas_esperados):
    """Compara os problemas apontados pelo revisor com os esperados, por achado e tipo."""
    previstos = {(p["achado"], p["tipo"]) for p in problemas_previstos if p.get("achado")}
    esperados = {(p["achado"], p["tipo"]) for p in problemas_esperados}
    return {"acertos": sorted(previstos & esperados), "faltas": sorted(esperados - previstos),
            "alarmes_falsos": sorted(previstos - esperados), "exato": previstos == esperados}


# ---------------- por modelo ----------------

RUBRICA = """Você avalia as leituras do relatório mensal de e-mail escritas por um agente. Você recebe o ponto
principal do mês, definido por quem montou o caso de teste, e os títulos e achados escritos pelo agente.

Dê nota 1 ou 0 a cada critério, com uma frase de justificativa:
- ponto_principal: o ponto principal do mês aparece em algum título ou achado, mesmo com outras palavras.
- fato_e_hipotese: nenhum texto afirma a causa de uma variação como fato; causas aparecem como hipótese.
- sem_projecao: nenhum texto prevê o comportamento futuro de um indicador.
- passos_conectados: cada próximo passo decorre do fato do mesmo achado.

Avalie só esses critérios. Estilo e preferência de redação não contam."""

CRITERIOS = ["ponto_principal", "fato_e_hipotese", "sem_projecao", "passos_conectados"]
FORMATO_JUIZ = {"type": "json_schema", "schema": {
    "type": "object",
    # A justificativa vem antes da nota: o modelo explica e depois decide.
    "properties": {c: {"type": "object", "properties": {"justificativa": {"type": "string"},
                                                         "nota": {"type": "integer", "enum": [0, 1]}},
                       "required": ["justificativa", "nota"], "additionalProperties": False} for c in CRITERIOS},
    "required": CRITERIOS,
    "additionalProperties": False,
}}


def avaliar_com_modelo(cliente, esperado, titulos, achados, modelo=cu.MODELO, total=None):
    """Nota de 0 a 4 da leitura, pelo avaliador por modelo. Devolve (nota, notas por critério)."""
    conteudo = (f"<ponto_principal>{esperado['ponto_principal']}</ponto_principal>\n\n"
                f"<titulos>{json.dumps(titulos, ensure_ascii=False, indent=1)}</titulos>\n\n"
                f"<achados>{json.dumps(achados, ensure_ascii=False, indent=1)}</achados>")
    resposta = cu.chamar(cliente, [{"role": "user", "content": conteudo}], sistema=RUBRICA, modelo=modelo,
                         esforco="low", formato=FORMATO_JUIZ, max_tokens=2000)
    if total is not None:
        cu.somar_uso(total, resposta.usage, modelo)
    texto = cu.texto_da_resposta(resposta)
    if texto is None:
        return None, {}
    notas = json.loads(texto)
    return sum(notas[c]["nota"] for c in CRITERIOS), notas

