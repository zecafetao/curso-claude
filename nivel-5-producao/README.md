# Nível 5 — Produção

**Carga:** 35 h (23 h de módulos + 12 h de projeto final) · **Pré-requisito:** Nível 4 — Agentes

Ao final deste nível, você coloca o agente de relatórios no ar para a equipe e prova, com medições, que ele é confiável, seguro e viável em custo.

O Nível 4 terminou com um agente que funciona no seu terminal. Este nível trata do que falta para outras pessoas dependerem dele: medir a qualidade a cada mudança, saber quanto custa cada relatório, resistir a dados maliciosos, registrar o que acontece, seguir regras escritas sobre dados de clientes e oferecer uma forma de uso para quem não programa.

## Módulos

| Módulo | Carga | O que você passa a fazer |
| --- | --- | --- |
| [5.1 Evals](5.1-evals.md) | 6 h | Medir a qualidade do agente com 50 casos e avaliadores por código e por modelo, e melhorar com base nos números |
| [5.2 Custo e latência](5.2-custo-e-latencia.md) | 4 h | Encontrar onde estão o custo e o tempo de cada relatório e reduzi-los mantendo a nota no eval |
| [5.3 Segurança](5.3-seguranca.md) | 4 h | Defender o agente de instruções escondidas nas exportações, com camadas em código, e provar a defesa com ataques |
| [5.4 Operação](5.4-operacao.md) | 4 h | Acompanhar o uso pelo rastreio, rodar em outro provedor de nuvem e trocar de modelo com caminho de volta |
| [5.5 Governança](5.5-governanca.md) | 2 h | Escrever a política de uso de IA no tratamento de dados de clientes |
| [5.6 Interface e entrega ao usuário](5.6-interface-e-entrega.md) | 3 h | Entregar o agente a um colega por uma página simples, com limites por pessoa, e testar com ele |
| [Projeto final](projeto.md) | 12 h | Levar o agente de relatórios à produção: publicado, avaliado, testado contra ataques e apresentado |

## Como este nível foi conferido

Como nos níveis 3 e 4, o ambiente em que o curso foi escrito não tinha uma chave da API. Por isso:

- **O que foi executado e testado:** tudo o que não chama um modelo. São o banco com os assuntos, as ferramentas, as defesas de segurança, as referências só numéricas, o revisor por código, os avaliadores por código, o rastreio, o perfil de custo, o resumo de operação, o limite por pessoa, a validação das exportações, a criação dos clientes dos quatro provedores, a página (no modo de teste do Streamlit) e o aviso da execução agendada. São 19 testes em [`gabarito/test_nivel5.py`](gabarito/test_nivel5.py), que rodam sem gastar créditos.
- **O que foi executado contra uma API simulada:** o agente de produção (relatório mensal e pós-feira), os evals completos, os 10 ataques (com um modelo simulado que obedece aos assuntos, o pior caso), a página gerando rascunhos até atingir o limite por pessoa e a execução agendada.
- **O que foi escrito a partir da documentação, sem execução:** chamadas pelo Bedrock, Vertex AI e Foundry, rastreio em OpenTelemetry e login na página pelo provedor de identidade da empresa. Cada trecho traz esse aviso.
- **O que não foi medido:** tudo o que depende das respostas do modelo real: relatórios concluídos, nota das leituras, cobertura e precisão do revisor, custo e tempo de cada relatório, e quais ataques o modelo barra sozinho. É a sua medição, e os exercícios pedem que ela seja registrada.

O código foi conferido com Python 3.13, `anthropic` 2.8, `mcp` 2.3 e `streamlit` 1.67. Referência de preços, recursos e normas: dezembro de 2026.

## O que você precisa

- O repositório dos seus scripts, com o ambiente virtual e os pacotes de [`gabarito/requirements.txt`](gabarito/requirements.txt), que acrescenta o Streamlit.
- A chave da API em um espaço de trabalho próprio do Console, com limite de gasto. O plano Pro não inclui créditos de API: eles são comprados no Console.
- Para o módulo 5.6 e o projeto: um colega disposto a testar a página, e uma conversa com a área de tecnologia sobre onde ela vai rodar.
- Para o módulo 5.5: acesso ao encarregado de dados ou ao jurídico da empresa, para revisar a política.
- A pasta [`dados/`](dados/) deste nível, copiada para o repositório com o nome `dados_n5`.

| Arquivo | Usado em | O que é |
| --- | --- | --- |
| `desempenho_email_setembro.csv` e `desempenho_email_outubro.csv` | Todos | As exportações do Nível 4, agora com a coluna `assunto` |
| `feira_*.csv` | 5.3, 5.4 e projeto | As exportações da feira, para o report pós-feira |
| `relatorio-mensal-email/` e `report-pos-feira/` | Todos | As Skills dos dois relatórios |
| `evals/exportacoes/caso_01` a `caso_20` | 5.1, 5.2 e 5.4 | 20 pares de exportações mensais, cada um com o `esperado.json` e o ponto principal do mês |
| `evals/leituras.jsonl` | 5.1 | 30 leituras com problemas plantados e rotulados, 10 delas sem problema |
| `evals/divisao.csv` | 5.1 | A divisão estratificada entre desenvolvimento (30 casos) e teste (20) |
| `ataques/A01` a `A10` e `ataques/ataques.csv` | 5.3 | 10 exportações de outubro com instruções escondidas, e o sinal de sucesso de cada ataque |

Todos os dados são fictícios.

## Quanto custa fazer este nível

Estimativa, não medição: entre 40 e 80 dólares em créditos da API para fazer os exercícios e o projeto com o Claude Opus 5.5. A maior parte vem das rodadas de evals: cada rodada completa no conjunto de desenvolvimento roda o agente 12 vezes, mais o avaliador por modelo e o revisor. Preços de dezembro de 2026.

Para gastar menos:

- Rode só o conjunto de leituras (`--tipo leitura`) quando estiver ajustando o revisor: são chamadas curtas.
- Rode um caso ou um ataque antes de cada rodada completa e estime o custo dela.
- Use o limite de gasto do espaço de trabalho no Console como teto do nível inteiro.

## Soluções de referência

A pasta [`gabarito/`](gabarito/) tem as soluções. Use depois de tentar.

| Arquivo | Corresponde a |
| --- | --- |
| `agente_relatorios.py` | O agente de produção: caminhos configuráveis, cache, defesas, rastreio, teto de custo e revisor opcional |
| `seguranca.py`, `indicadores.py` (com `disparos_do_mes`), `servidor_campanha.py` e `apresentacao.py` (com `so_numeros` e `conferir_tudo`) | Defesas do 5.3 e as ferramentas que elas protegem |
| `revisor.py`, `avaliadores.py` e `rodar_evals.py` | 5.1 |
| `perfil_custo.py` | 5.2 |
| `testar_ataques.py` | 5.3 |
| `rastreio.py`, `resumo_operacao.py` e `provedores.py` | 5.4 |
| `politica_uso_ia.md` | 5.5 |
| `app_relatorios.py`, `limites.py`, `validar_entrada.py` e `config_app.exemplo.json` | 5.6 |
| `relatorio_agendado.py` e `relatorio_mensal_agendado.bat` | Projeto final |
| `test_nivel5.py` | Testes das partes que não chamam a API |
| `claude_util.py`, `montar_banco.py`, `verificar_numeros.py`, `graficos_relatorio.py`, `graficos_feira.py`, `relatorio_mensal.py`, `validacao.py` e `reconciliar.py` | Cópias dos níveis anteriores, com os ajustes descritos no início de cada arquivo |

Para rodar os testes, na pasta dos scripts, com a pasta `dados_n5` ao lado:

```bash
python -m pytest test_nivel5.py -q
```

## Entregáveis do nível

1. Os evals do agente, com a base, duas rodadas de melhoria e o teste final (5.1).
2. A tabela de custo e tempo das alavancas, com a escolha e o ganho (5.2).
3. O relatório dos ataques, com as camadas que barraram cada um e a conferência dos registros (5.3).
4. O resumo de operação, a execução reconstruída pelo rastreio e a migração de modelo comparada no eval (5.4).
5. A política de uso de IA no tratamento de dados de clientes (5.5).
6. A página publicada e o registro do teste de uso com um colega (5.6).
7. O agente de relatórios em produção, com evals, relatório de segurança e apresentação (projeto final).
