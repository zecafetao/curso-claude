"""Página para um colega gerar o rascunho do relatório mensal de e-mail sem usar o terminal.

Solução de referência do módulo 5.6. A página foi executada e testada com o modo de teste do Streamlit, com o
agente ligado a um servidor simulado da API. Não foi executada com uma chave real.

Para abrir, na pasta dos scripts, com o ambiente virtual ativado:
    streamlit run app_relatorios.py

Para colegas da mesma rede abrirem pelo navegador (http://<endereço do computador>:8501):
    streamlit run app_relatorios.py --server.address 0.0.0.0

A configuração fica em config_app.json, ao lado deste arquivo: nomes das pessoas autorizadas e limites por pessoa.
"""

import asyncio
import json
import shutil
import tempfile
from datetime import datetime
from pathlib import Path

import anthropic
import streamlit as st

import agente_relatorios as ag
import apresentacao as ap
import limites as lm
import provedores as pv
import rastreio as rt
import validar_entrada as ve

PASTA = Path(__file__).resolve().parent
CONFIG_PADRAO = {"pessoas": ["Ana", "Bruno"], "limite_usd": lm.LIMITE_MENSAL_USD,
                 "limite_relatorios": lm.LIMITE_MENSAL_RELATORIOS, "pasta_registros": "registros_app"}
PASSOS = {
    "indicadores_email": "Calculando os indicadores do mês",
    "comparar_meses": "Comparando com o mês anterior",
    "indicadores_por_publico": "Separando os resultados por público",
    "anomalias_de_clique": "Procurando cliques fora do normal",
    "disparos_do_mes": "Olhando os assuntos de melhor e pior desempenho",
    "verificar_textos": "Conferindo os números dos textos",
    "montar_relatorio": "Montando a apresentação",
}
SITUACOES = {
    "sem_relatorio": "O agente terminou sem montar o rascunho. Tente de novo; se acontecer outra vez, avise a pessoa "
                     "responsável pela ferramenta.",
    "recusado": "O pedido foi recusado pelo modelo. Avise a pessoa responsável pela ferramenta.",
    "teto_de_custo": "A execução passou do custo máximo permitido e foi interrompida. Avise a pessoa responsável.",
    "limite_de_voltas": "O agente não terminou dentro do número máximo de passos. Tente de novo; se acontecer outra "
                        "vez, avise a pessoa responsável.",
}


def configuracao():
    arquivo = PASTA / "config_app.json"
    if arquivo.exists():
        return {**CONFIG_PADRAO, **json.loads(arquivo.read_text(encoding="utf-8"))}
    return CONFIG_PADRAO


def mensagem_de_erro(erro):
    """Uma frase que a pessoa consegue usar, sem o detalhe técnico."""
    hora = datetime.now().strftime("%d/%m %H:%M")
    if isinstance(erro, (anthropic.AuthenticationError, anthropic.PermissionDeniedError)):
        return "A ferramenta não está conectada ao serviço do Claude. Avise a pessoa responsável pela ferramenta."
    if isinstance(erro, anthropic.RateLimitError):
        return "Muitos pedidos ao mesmo tempo. Espere alguns minutos e tente de novo."
    if isinstance(erro, anthropic.APIConnectionError):
        return "Sem conexão com o serviço do Claude. Confira a internet e tente de novo."
    if isinstance(erro, anthropic.APIStatusError) and erro.status_code in (500, 529):
        return "O serviço do Claude está sobrecarregado. Tente de novo em alguns minutos."
    if isinstance(erro, anthropic.BadRequestError):
        return f"O serviço recusou o pedido. Avise a pessoa responsável, informando o horário: {hora}."
    return f"Aconteceu um erro inesperado. Avise a pessoa responsável, informando o horário: {hora}."


def gerar(pessoa, arquivos, mes, mes_comparacao, limites, teto, config, area_de_status):
    """Grava os arquivos enviados, roda o agente e devolve o resultado, com os arquivos lidos em memória."""
    trabalho = Path(tempfile.mkdtemp(prefix="relatorio_"))
    entrada, saida = trabalho / "entrada", trabalho / "saida"
    entrada.mkdir()
    for mes_do_arquivo, conteudo in arquivos.items():
        (entrada / f"desempenho_email_{ag.nome_arquivo(mes_do_arquivo)}.csv").write_bytes(conteudo)
    rastreio = rt.Rastreio(PASTA / config["pasta_registros"] / "rastreio.jsonl", pessoa=pessoa)
    opcoes = pv.opcoes_do_provedor()
    try:
        resultado = asyncio.run(ag.executar(
            pv.criar_cliente(assincrono=True), "mensal", entrada, saida, mes, mes_comparacao,
            modelo=opcoes["modelo"], usar_plano_b=opcoes["usar_plano_b"], rastreio=rastreio,
            teto_usd=min(ag.TETO_USD, teto), mostrar=lambda texto: area_de_status.write(
                PASSOS.get(texto.split()[-1], "Trabalhando"))))
    except Exception as erro:          # a pessoa vê uma frase; o rastreio guarda o tipo do erro
        rastreio.evento("erro", classe=type(erro).__name__)
        limites.registrar(pessoa, 0.0, False)
        shutil.rmtree(trabalho, ignore_errors=True)
        return {"erro": mensagem_de_erro(erro)}
    limites.registrar(pessoa, resultado["custo_usd"], resultado["situacao"] == "concluido")
    arquivos_gerados = {Path(a).name: Path(a).read_bytes() for a in resultado["arquivos"] or []}
    shutil.rmtree(trabalho, ignore_errors=True)
    return {**resultado, "arquivos_gerados": arquivos_gerados}


def pagina():
    config = configuracao()
    st.set_page_config(page_title="Rascunho do relatório mensal")
    st.title("Rascunho do relatório mensal de e-mail")
    st.caption("Envie as exportações de desempenho por disparo do mês do relatório e do mês anterior. O rascunho "
               "sai com a lista de conferência de cada número e passa por revisão antes de ir ao cliente.")

    limites = lm.Limites(PASTA / config["pasta_registros"] / "uso.json", config["limite_usd"], config["limite_relatorios"])
    pessoa = st.sidebar.selectbox("Quem está usando", config["pessoas"], index=None, placeholder="Escolha o seu nome")
    if pessoa:
        uso = limites.uso(pessoa)
        st.sidebar.write(f"Neste mês: {uso['relatorios']} rascunho(s), "
                         f"US$ {uso['custo_usd']:.2f}".replace(".", ",") +
                         f" de US$ {config['limite_usd']:.2f}".replace(".", ","))

    envio_atual = st.file_uploader("Exportação do mês do relatório (CSV)", type="csv", key="atual")
    envio_anterior = st.file_uploader("Exportação do mês anterior (CSV)", type="csv", key="anterior")

    problemas, meses = [], {}
    for rotulo, envio in (("atual", envio_atual), ("anterior", envio_anterior)):
        if envio is not None:
            _, mes, encontrados = ve.ler_exportacao_email(envio.name, envio.getvalue())
            problemas += encontrados
            meses[rotulo] = mes
    if len(meses) == 2 and not problemas:
        problemas += ve.conferir_par(meses["atual"], meses["anterior"])
    for problema in problemas:
        st.error(problema)
    pronto = pessoa is not None and len(meses) == 2 and not problemas
    if pronto:
        st.info(f"Relatório de {ap.nome_do_mes(meses['atual'])}, comparado com {ap.nome_do_mes(meses['anterior'])}.")

    if st.button("Gerar rascunho", type="primary", disabled=not pronto):
        pode, teto = limites.pode_rodar(pessoa)
        if not pode:
            st.error(teto)
            return
        with st.status("Gerando o rascunho. Leva alguns minutos.", expanded=True) as status:
            arquivos = {meses["atual"]: envio_atual.getvalue(), meses["anterior"]: envio_anterior.getvalue()}
            st.session_state["ultimo"] = gerar(pessoa, arquivos, meses["atual"], meses["anterior"], limites, teto,
                                               config, status)
            concluido = st.session_state["ultimo"].get("situacao") == "concluido"
            status.update(label="Rascunho pronto." if concluido else "Não foi possível gerar o rascunho.",
                          state="complete" if concluido else "error")

    ultimo = st.session_state.get("ultimo")
    if not ultimo:
        return
    if "erro" in ultimo:
        st.error(ultimo["erro"])
    elif ultimo["situacao"] != "concluido":
        st.warning(SITUACOES[ultimo["situacao"]])
    else:
        st.success("Rascunho pronto para revisão. Confira os números pela lista de conferência antes de enviar.")
        for nome, conteudo in ultimo["arquivos_gerados"].items():
            tipo = ("application/vnd.openxmlformats-officedocument.presentationml.presentation"
                    if nome.endswith(".pptx") else "text/csv")
            st.download_button(f"Baixar {nome}", conteudo, file_name=nome, mime=tipo)
        if ultimo.get("texto_final"):
            st.markdown("**O que o agente diz sobre o rascunho**")
            st.markdown(ultimo["texto_final"])


pagina()
