"""Monta o banco SQLite da campanha a partir das exportações em CSV.

Versão do Nível 5: guarda a coluna assunto, quando a exportação a tem, e monta só as tabelas cujos
arquivos existem na pasta (um caso de avaliação tem só as exportações de e-mail). Executado e testado.

Uso:
    python montar_banco.py dados_n4 dados_n4/campanha.db

O banco é recriado do zero a cada execução. Os arquivos CSV não são alterados.
"""

import sqlite3
import sys
from pathlib import Path

import pandas as pd

import relatorio_mensal as rm

DISPAROS_WHATSAPP = [
    # disparo, data, tema. Dados fictícios da campanha de WhatsApp da Expo Modelo 2026.
    ("D1", "2026-10-13", "Convite para credenciamento"),
    ("D2", "2026-10-17", "Programação e rodada de negócios"),
    ("D3", "2026-10-19", "Lembrete na véspera da feira"),
]


def ler_csv(caminho, separador=";"):
    """Lê um CSV com tudo como texto."""
    return pd.read_csv(caminho, sep=separador, dtype=str, keep_default_na=False, encoding="utf-8")


def tabela_disparos_email(pasta):
    """Junta as exportações de e-mail dos meses em uma tabela, com mês e público."""
    partes = []
    for arquivo in sorted(Path(pasta).glob("desempenho_email_*.csv")):
        base = rm.ler_desempenho(arquivo)
        base["mes"] = base["data_envio"].dt.strftime("%Y-%m")
        base["data_envio"] = base["data_envio"].dt.strftime("%Y-%m-%d")
        partes.append(base)
    tabela = pd.concat(partes, ignore_index=True)
    colunas = ["disparo", "mes", "data_envio", "hora_envio", "publico", "enviadas", "entregues",
               "aberturas_unicas", "cliques_unicos", "descadastros"]
    if "assunto" in tabela.columns:
        colunas.insert(4, "assunto")
    return tabela[colunas]


ARQUIVOS_DA_FEIRA = {
    "whatsapp_tentativas": "feira_whatsapp_tentativas.csv",
    "credenciados": "feira_credenciados.csv",
    "visitantes": "feira_visitantes.csv",
    "inscritos_evento": "feira_inscritos_evento.csv",
}


def montar(pasta, caminho_banco, so_email=False):
    """Cria o banco com as tabelas da campanha. Devolve a quantidade de linhas por tabela.

    Monta as tabelas da feira só para os arquivos que existem na pasta, ou nenhuma, com so_email=True.
    """
    pasta, caminho_banco = Path(pasta), Path(caminho_banco)
    caminho_banco.unlink(missing_ok=True)
    tabelas = {"disparos_email": tabela_disparos_email(pasta)}
    for tabela, arquivo in ARQUIVOS_DA_FEIRA.items():
        if not so_email and (pasta / arquivo).exists():
            tabelas[tabela] = ler_csv(pasta / arquivo)
    if "whatsapp_tentativas" in tabelas:
        tabelas["disparos_whatsapp"] = pd.DataFrame(DISPAROS_WHATSAPP, columns=["disparo", "data_envio", "tema"])
        tabelas["whatsapp_tentativas"]["tentativa"] = pd.to_numeric(tabelas["whatsapp_tentativas"]["tentativa"])
    conexao = sqlite3.connect(caminho_banco)
    try:
        for nome, tabela in tabelas.items():
            tabela.to_sql(nome, conexao, index=False)
        conexao.commit()
    finally:
        conexao.close()          # fechar libera o arquivo, o que importa no Windows
    return {nome: len(tabela) for nome, tabela in tabelas.items()}


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Uso: python montar_banco.py pasta_dos_csv caminho_do_banco.db")
        sys.exit(1)
    for nome, linhas in montar(sys.argv[1], sys.argv[2]).items():
        print(f"{nome}: {linhas} linhas")
