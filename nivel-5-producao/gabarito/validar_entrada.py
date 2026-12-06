"""Confere as exportações enviadas na página antes de gastar uma chamada ao modelo.

Solução de referência do módulo 5.6. Executado e testado. Não chama nenhuma API.

Cada problema vira uma frase que uma pessoa sem conhecimento de programação consegue resolver: qual arquivo, o que
está errado e o que fazer.
"""

import io

import pandas as pd

COLUNAS_EMAIL = ["disparo", "data_envio", "hora_envio", "enviadas", "entregues", "aberturas_unicas", "cliques_unicos",
                 "descadastros"]
NUMERICAS = ["enviadas", "entregues", "aberturas_unicas", "cliques_unicos", "descadastros"]


def ler_exportacao_email(nome, conteudo):
    """Lê o CSV enviado. Devolve (tabela, mês 'AAAA-MM' ou None, lista de problemas)."""
    problemas = []
    try:
        tabela = pd.read_csv(io.BytesIO(conteudo), dtype=str, keep_default_na=False, encoding="utf-8")
    except UnicodeDecodeError:
        return None, None, [f"{nome}: o arquivo não está em UTF-8. Exporte de novo do CRM escolhendo a codificação UTF-8."]
    except (pd.errors.ParserError, pd.errors.EmptyDataError):
        return None, None, [f"{nome}: o arquivo está vazio ou não é um CSV. Confira se escolheu a exportação de desempenho."]
    if len(tabela.columns) == 1 and ";" in tabela.columns[0]:
        return None, None, [f"{nome}: as colunas estão separadas por ponto e vírgula. A exportação de desempenho usa "
                            "vírgula: exporte de novo com o formato CSV padrão do CRM."]
    faltando = [c for c in COLUNAS_EMAIL if c not in tabela.columns]
    if faltando:
        problemas.append(f"{nome}: faltam as colunas {', '.join(faltando)}. Use a exportação 'Desempenho por disparo'.")
        return None, None, problemas
    if tabela.empty:
        return None, None, [f"{nome}: a exportação não tem nenhum disparo."]
    for coluna in NUMERICAS:
        invalidos = pd.to_numeric(tabela[coluna], errors="coerce").isna().sum()
        if invalidos:
            problemas.append(f"{nome}: {invalidos} linha(s) com valor não numérico na coluna {coluna}.")
    datas = pd.to_datetime(tabela["data_envio"], format="%Y-%m-%d", errors="coerce")
    if datas.isna().any():
        problemas.append(f"{nome}: {int(datas.isna().sum())} linha(s) com data_envio fora do formato AAAA-MM-DD.")
        return tabela, None, problemas
    meses = sorted(datas.dt.strftime("%Y-%m").unique())
    if len(meses) > 1:
        problemas.append(f"{nome}: o arquivo mistura os meses {', '.join(meses)}. Exporte um mês por arquivo.")
        return tabela, None, problemas
    return tabela, meses[0], problemas


def mes_anterior(mes):
    ano, numero = int(mes[:4]), int(mes[5:])
    return f"{ano - 1}-12" if numero == 1 else f"{ano}-{numero - 1:02d}"


def conferir_par(mes_atual, mes_comparacao):
    """Problemas da combinação dos dois arquivos do relatório mensal."""
    if mes_atual == mes_comparacao:
        return ["Os dois arquivos são do mesmo mês. Envie o mês do relatório e o mês anterior."]
    if mes_comparacao != mes_anterior(mes_atual):
        return [f"O arquivo de comparação é de {mes_comparacao}, mas o mês anterior a {mes_atual} é "
                f"{mes_anterior(mes_atual)}. Confira se trocou os arquivos."]
    return []
