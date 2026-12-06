"""Cria o cliente da API no provedor escolhido: Anthropic, Amazon Bedrock, Google Cloud Vertex AI ou Microsoft Foundry.

Solução de referência do módulo 5.4. A criação dos clientes foi executada e testada; as chamadas por Bedrock,
Vertex AI e Foundry não foram feitas, porque o ambiente de escrita não tinha contas nessas nuvens.

O provedor sai da variável de ambiente PROVEDOR_CLAUDE (anthropic, bedrock, vertex ou foundry), e o modelo pode
ser trocado pela variável MODELO_CLAUDE, sem mudar o código: é assim que se migra de modelo e se volta atrás
(módulo 5.4). Cada nuvem tem as próprias credenciais, que também vêm do ambiente, nunca do código:

    anthropic  ANTHROPIC_API_KEY
    bedrock    AWS_REGION e as credenciais da AWS (perfil, variáveis da AWS ou AWS_BEARER_TOKEN_BEDROCK)
    vertex     CLOUD_ML_REGION, ANTHROPIC_VERTEX_PROJECT_ID e o login do Google Cloud (gcloud auth application-default login)
    foundry    ANTHROPIC_FOUNDRY_RESOURCE e ANTHROPIC_FOUNDRY_API_KEY

Diferenças que afetam o agente de relatórios (documentação de novembro de 2026):
- o nome do modelo muda no Bedrock, que usa o prefixo "anthropic.";
- o plano B automático para recusas (fallbacks) existe só na API da Anthropic: nos outros, fica desligado;
- busca e leitura da web não existem no Bedrock; no Vertex AI, só a busca básica. O agente de relatórios não usa
  a web, mas o agente de estudo de mercado do Nível 4 usa.
"""

import os

import anthropic

PROVEDORES = {
    "anthropic": {"modelo": "claude-opus-5-5", "plano_b_para_recusas": True, "web": "busca e leitura"},
    "bedrock": {"modelo": "anthropic.claude-opus-5-5", "plano_b_para_recusas": False, "web": "não"},
    "vertex": {"modelo": "claude-opus-5-5", "plano_b_para_recusas": False, "web": "só a busca básica"},
    "foundry": {"modelo": "claude-opus-5-5", "plano_b_para_recusas": False, "web": "busca e leitura"},
}


def provedor_escolhido():
    provedor = os.environ.get("PROVEDOR_CLAUDE", "anthropic")
    if provedor not in PROVEDORES:
        raise ValueError(f"PROVEDOR_CLAUDE inválido: {provedor}. Use {', '.join(PROVEDORES)}.")
    return provedor


def criar_cliente(provedor=None, assincrono=False):
    """O cliente do provedor, síncrono ou assíncrono. As credenciais vêm do ambiente."""
    provedor = provedor or provedor_escolhido()
    if provedor == "anthropic":
        return anthropic.AsyncAnthropic() if assincrono else anthropic.Anthropic()
    if provedor == "bedrock":
        classe = anthropic.AsyncAnthropicBedrock if assincrono else anthropic.AnthropicBedrock
        return classe(aws_region=os.environ.get("AWS_REGION"))
    if provedor == "vertex":
        classe = anthropic.AsyncAnthropicVertex if assincrono else anthropic.AnthropicVertex
        return classe(region=os.environ["CLOUD_ML_REGION"], project_id=os.environ["ANTHROPIC_VERTEX_PROJECT_ID"])
    classe = anthropic.AsyncAnthropicFoundry if assincrono else anthropic.AnthropicFoundry
    return classe()           # lê ANTHROPIC_FOUNDRY_RESOURCE e ANTHROPIC_FOUNDRY_API_KEY


def opcoes_do_provedor(provedor=None):
    """O modelo e se o plano B para recusas pode ser usado, para passar ao agente.

    MODELO_CLAUDE, quando definida, troca o modelo padrão do provedor. No Bedrock, use o nome com o prefixo
    "anthropic.". O plano B fica desligado no Haiku 5.5, que não o tem.
    """
    provedor = provedor or provedor_escolhido()
    configuracao = PROVEDORES[provedor]
    modelo = os.environ.get("MODELO_CLAUDE") or configuracao["modelo"]
    plano_b = configuracao["plano_b_para_recusas"] and "haiku" not in modelo
    return {"modelo": modelo, "usar_plano_b": plano_b}
