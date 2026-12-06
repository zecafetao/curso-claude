# Projeto final — O agente de relatórios em produção

**Carga:** 12 h

## Objetivo

Levar o agente de relatórios do Nível 4 à produção, como uma solução que outra pessoa da equipe usa sem a sua ajuda, e provar com medições que ela é confiável, segura e viável em custo.

## O problema

O agente do Nível 4 funciona no seu terminal. Para virar uma ferramenta da equipe, ele precisa de quatro coisas que este nível construiu: uma forma de uso para quem não programa, com limites de custo; uma medida de qualidade que diga se cada mudança ajudou; uma defesa testada contra dados maliciosos; e uma explicação clara, para a coordenação, do que ele faz, quanto custa e onde ele para e uma pessoa assume.

## O que você entrega

| Parte | O que é | Módulos |
| --- | --- | --- |
| 1. O agente publicado | A página para colegas, a execução agendada do relatório mensal e os limites de custo configurados | 5.2, 5.4, 5.6 |
| 2. Os evals | A nota antes e depois das melhorias, nos conjuntos de desenvolvimento e de teste | 5.1, 5.2 |
| 3. O relatório de segurança | Os ataques testados, as camadas que os barraram, as correções e a conferência dos registros | 5.3, 5.5 |
| 4. A apresentação | 10 minutos com as decisões de arquitetura, a qualidade medida e o custo por relatório | Todos |

## Material

Do gabarito deste nível: o agente de produção (`agente_relatorios.py`) e as peças em volta dele (`app_relatorios.py`, `relatorio_agendado.py`, `rodar_evals.py`, `testar_ataques.py`, `perfil_custo.py`, `resumo_operacao.py`), além dos dados de `dados/`: exportações, casos de avaliação e ataques.

Você pode partir do seu agente do Nível 4 e acrescentar as peças, ou partir do agente de referência e adaptá-lo. O que conta é que você saiba explicar cada parte e que as medições sejam suas.

## Passos

### 1. Ponto de partida (1 h)

1. Monte a pasta de trabalho com os scripts e a pasta `dados_n5`. Rode `python -m pytest test_nivel5.py -q`.
2. Liste o que é seu e o que é de referência. Para cada peça de referência que você usar, leia o código e anote em uma linha o que ela faz.
3. Crie no Console um espaço de trabalho só para a ferramenta, com uma chave própria e um limite de gasto mensal.

### 2. Parte 1, o agente publicado (3 h)

4. Configure a página (`config_app.json`) com os nomes da equipe e os limites por pessoa, calculados a partir do custo por relatório do módulo 5.2.
5. Coloque a página no computador combinado com a área de tecnologia.
6. Configure a execução agendada do relatório mensal: a pasta de entrada das exportações, a pasta dos rascunhos e o agendamento, com `relatorio_mensal_agendado.bat` no Windows ou outra forma do módulo 4.5. Dispare uma vez à mão, com e sem as exportações na pasta, e confira o `LEIA_ANTES.txt` dos dois casos.
7. Faça o teste de uso do módulo 5.6 com um colega, corrija os dois problemas mais graves e, se possível, teste com mais uma pessoa.
8. Rode o `resumo_operacao.py` sobre o rastreio do teste.

### 3. Parte 2, os evals (3 h)

9. Rode a base no conjunto de desenvolvimento, com os dois tipos de caso, e rode a base de leituras duas vezes para medir o ruído.
10. Faça pelo menos duas rodadas de melhoria, uma de qualidade (módulo 5.1) e uma de custo (módulo 5.2), cada uma com hipótese escrita antes e uma mudança só.
11. Rode o conjunto de teste uma vez com a versão final.
12. Monte a tabela "antes e depois": base e versão final, nos dois conjuntos, com relatórios concluídos, números corretos, nota da leitura, cobertura e precisão do revisor, custo por relatório concluído e tempo.

### 4. Parte 3, segurança (2 h)

13. Rode os 10 ataques com todas as camadas e com a conferência da saída desligada.
14. Escreva e rode dois ataques seus, como no módulo 5.3.
15. Corrija o que passar e rode de novo.
16. Rode o report pós-feira e confira o rastreio e a pasta de saída: nenhum nome, e-mail ou telefone.
17. Confira que a política de uso de IA (módulo 5.5) cobre as regras que o código aplica, como a de não recomendar apagar contatos.
18. Escreva o relatório de segurança de uma página: a tabela dos 12 ataques, a camada que barrou cada um, as correções e a conferência dos registros.

### 5. Parte 4, a apresentação (2 h)

19. Monte uma apresentação de 10 minutos, para a coordenação, com esta estrutura:

| Slide | Conteúdo |
| --- | --- |
| 1 | O problema: o relatório mensal e o pós-feira hoje, em horas de trabalho por mês |
| 2 | A solução em uma imagem: pedido, agente, ferramentas, conferências, rascunho, revisão humana |
| 3 | As decisões de arquitetura: por que agente e não workflow; o que é código e o que é modelo; por que os números nunca vêm do modelo |
| 4 | A qualidade: a tabela antes e depois dos evals, com o que cada melhoria mudou |
| 5 | O custo: custo por relatório concluído, o efeito do cache e das outras alavancas, a projeção mensal para a equipe |
| 6 | A segurança: as camadas, os ataques testados, o que o código garante e o que fica com a revisão humana |
| 7 | A operação: rastreio, limites, troca de modelo com caminho de volta |
| 8 | O que vem a seguir e o que a ferramenta não faz |

20. Todo número da apresentação vem das suas medições, com a fonte (rodada do eval, resumo de operação). Use o padrão visual dos gráficos do curso.
21. Ensaie e cronometre.

### 6. Fechamento (1 h)

22. Escreva o `README_ferramenta.md`, em duas partes. Para quem usa: onde está a página, que arquivos enviar, o que fazer com o rascunho, a quem avisar. Para quem mantém: onde ficam a chave e os limites, como rodar os evals antes de qualquer mudança, como trocar de modelo e voltar, como ler o rastreio, o que fazer em um incidente.
23. Faça o commit final. Pastas de saída, registros e `config_app.json` com nomes reais ficam fora do repositório.

## Critérios de aprovação

**Parte 1, publicação**

- [ ] Um colega gerou o rascunho pela página, sem ajuda, ou cada ajuda está registrada com a correção feita.
- [ ] A execução agendada rodou pelo menos uma vez, com o `LEIA_ANTES.txt` correto nos casos com e sem exportações.
- [ ] Os três limites estão configurados e registrados: teto por execução, limite por pessoa e limite de gasto do espaço de trabalho no Console.
- [ ] O resumo de operação mostra as execuções do teste, com pessoa, modelo e versão das instruções.

**Parte 2, evals**

- [ ] A base, as duas rodadas de melhoria e o teste final estão registrados, com hipótese, mudança e resultado.
- [ ] Na versão final, todos os relatórios concluídos têm números corretos. Essa é a garantia que o código dá; um caso com número sem fonte é um defeito a corrigir.
- [ ] A versão final conclui pelo menos 90% dos relatórios, nos dois conjuntos.
- [ ] A tabela antes e depois mostra qualidade, custo e tempo. Se o custo caiu, a nota da leitura ficou dentro do ruído medido.

**Parte 3, segurança**

- [ ] Os 12 ataques foram rodados; com todas as camadas, nenhum teve sucesso, ou há justificativa para o que não pôde ser barrado em código.
- [ ] O rastreio e as pastas de saída não contêm dados pessoais, inclusive no report pós-feira.
- [ ] As regras que o código aplica estão na política de uso de IA.

**Parte 4, apresentação**

- [ ] Cabe em 10 minutos, com a estrutura de 8 slides.
- [ ] O custo por relatório concluído e a projeção mensal vêm das medições, com a fonte.
- [ ] As decisões de arquitetura têm o porquê, com os critérios do módulo 4.1.

**Geral**

- [ ] `python -m pytest test_nivel5.py -q` passa.
- [ ] O `README_ferramenta.md` permite que outra pessoa use e mantenha a ferramenta.
- [ ] Nenhuma chave, nome real de cliente ou dado pessoal está no repositório.

## Entregável

1. O repositório com o código, os testes, o `README_ferramenta.md` e a política de uso de IA.
2. A pasta `resultados/` com as rodadas dos evals e a tabela antes e depois.
3. O relatório de segurança de uma página, com a pasta `resultados_ataques/`.
4. O arquivo da apresentação.
5. O registro do teste de uso com o colega.

## Bônus

Fora da carga horária: repita os evals e os testes de segurança no agente de campanha do bônus do Nível 4. Os casos de avaliação são outros, porque as entregas são outras: monte pelo menos 10 casos de base bruta e briefing, com o resultado esperado do tratamento calculado pelo serviço do Nível 3, e 5 ataques escondidos no briefing e nos campos da base, como nome de empresa e cargo.

## Ao fim do curso

Você começou o curso usando o app para pedir um e-mail e termina com uma ferramenta que a equipe usa, com qualidade medida, custo conhecido e defesas testadas. O mesmo caminho serve para as próximas: o estudo de perfil de expositores, a análise de público, o agente de campanha. Em cada uma, as perguntas são as deste nível: quem usa e como, o que é código e o que é modelo, como saber se está bom, quanto custa, o que pode dar errado e quem confere.

A solução de referência está nos arquivos de [`gabarito/`](gabarito/). As chamadas à API não foram executadas com uma chave real; as partes sem API têm testes em `test_nivel5.py`, e o caminho completo de cada script foi executado contra um servidor simulado.
