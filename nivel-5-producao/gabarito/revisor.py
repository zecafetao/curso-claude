"""Revisão das leituras do relatório: números por código, interpretação pelo modelo.

Solução de referência do módulo 5.1. A parte de código foi executada e testada; a chamada ao modelo foi
executada contra um servidor simulado.

O revisor recebe os resultados das ferramentas e os três achados e devolve a lista de problemas, cada um com
o achado (1 a 3) e o tipo. É o componente medido pelo conjunto de leituras dos evals.

Tipos de problema:
    numero_sem_fonte      número que não está nos resultados (conferido por código)
    causalidade_indevida  afirma a causa de uma variação como fato, sem experimento que a sustente
    projecao              prevê o comportamento futuro de um indicador
    base_pequena          tira conclusão geral de um grupo com base pequena, sem ressalva
    passo_desconectado    o próximo passo não decorre do fato do achado
"""

import json

import apresentacao as ap
import claude_util as cu
import verificar_numeros as vn

TIPOS_DO_MODELO = ["causalidade_indevida", "projecao", "base_pequena", "passo_desconectado"]
TIPOS = ["numero_sem_fonte"] + TIPOS_DO_MODELO

INSTRUCOES = """Você revisa as leituras dos relatórios de campanha de uma agência de marketing antes que eles vão
para o cliente. Os números já foram conferidos por um programa: não confira números. Confira a interpretação.

Para cada um dos três achados, aponte apenas estes problemas:
- causalidade_indevida: o texto afirma como fato a causa de uma variação ou de uma diferença entre grupos
  (porque, graças a, por causa de, devido a, fez aumentar, reduziu), sem um teste com grupo de controle sorteado
  que a sustente. Uma causa apresentada como hipótese não é problema.
- projecao: o texto prevê o comportamento futuro de um indicador (deve, vai, a tendência é, a expectativa é).
- base_pequena: o texto tira uma conclusão geral (melhor, mais engajado, modelo a seguir) de um grupo com
  menos de mil entregues, sem ressalvar o tamanho da base. Confira o número de entregues nos resultados.
- passo_desconectado: o próximo passo não decorre do fato do achado, ou trata de outro assunto.

Se um achado não tiver nenhum desses problemas, não o mencione. Não aponte estilo, tom ou preferência de redação."""

FORMATO = {"type": "json_schema", "schema": {
    "type": "object",
    "properties": {"problemas": {"type": "array", "items": {
        "type": "object",
        "properties": {
            "achado": {"type": "integer", "enum": [1, 2, 3]},
            "tipo": {"type": "string", "enum": TIPOS_DO_MODELO},
            "trecho": {"type": "string"},
            "explicacao": {"type": "string"},
        },
        "required": ["achado", "tipo", "trecho", "explicacao"],
        "additionalProperties": False,
    }}},
    "required": ["problemas"],
    "additionalProperties": False,
}}


def problemas_de_numero(resultados, achados):
    """A parte de código: números sem fonte, por achado."""
    referencias = [ap.so_numeros(r) for r in resultados.values()]
    encontrados = []
    for indice, achado in enumerate(achados, start=1):
        for item in vn.verificar(" ".join(achado.values()), referencias)["sem_fonte"]:
            encontrados.append({"achado": indice, "tipo": "numero_sem_fonte", "trecho": item["numero"],
                                "explicacao": "Número que não está nos resultados das ferramentas."})
    return encontrados


def mensagem(resultados, achados):
    return (f"<resultados>\n{json.dumps(resultados, ensure_ascii=False, sort_keys=True)}\n</resultados>\n\n"
            f"<achados>\n{json.dumps(achados, ensure_ascii=False, indent=1)}\n</achados>")


def revisar(cliente, resultados, achados, modelo=cu.MODELO, esforco="low", total=None):
    """Devolve a lista de problemas: os de número, por código, e os de interpretação, pelo modelo."""
    problemas = problemas_de_numero(resultados, achados)
    resposta = cu.chamar(cliente, [{"role": "user", "content": mensagem(resultados, achados)}],
                         sistema=INSTRUCOES, modelo=modelo, esforco=esforco, formato=FORMATO, max_tokens=4000)
    if total is not None:
        cu.somar_uso(total, resposta.usage, modelo)
    texto = cu.texto_da_resposta(resposta)
    if texto is None:
        return problemas + [{"achado": 0, "tipo": "recusa", "trecho": "", "explicacao": "O modelo recusou a revisão."}]
    return problemas + json.loads(texto)["problemas"]
