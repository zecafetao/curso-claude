# Instruções para escrever este curso

Este repositório guarda um curso de Claude em português do Brasil, escrito por etapas. A ementa aprovada é a fonte do escopo: https://claude.ai/artifact/Rwj1rQMrJJyRVJBjrqp6HV (ler com a ferramenta de docs, não por web fetch). O `README.md` da raiz mostra o que já está pronto.

## Aluno

- Analista de dados de CRM e marketing em uma empresa que atende organizadores de feiras de negócios.
- Rotina: tratamento de bases para importação em CRM, segmentação de público, conteúdo de e-mail, e-mails e landing pages em HTML, estudos de público em plataformas de big data, estudos de mercado.
- Entregas recorrentes: relatório mensal de e-mail, report pós-feira (e-mail, WhatsApp, credenciamento e visitação) e estudo de perfil de expositores com universo de empresas parecidas.
- Tem lógica de programação, mas não programa em nenhuma linguagem. Python é ensinado na etapa Ponte.
- Objetivo: primeiro ganhar produtividade no trabalho, depois construir produtos e soluções.
- Plano Pro (informado em dezembro de 2026). Pela página de preços de dezembro de 2026, o Pro inclui Claude Code, Cowork e tarefas agendadas, Claude in Chrome, Claude para Microsoft 365, pesquisa aprofundada, Projects, memória, Skills, conectores e Claude Design. Não inclui créditos mensais de API (os níveis 3 a 5 exigem comprar créditos no Console), o Fable (cobrado em créditos de uso), o compartilhamento de Projects nem os controles de administração dos planos Team e Enterprise. Exemplos e exercícios devem funcionar no Pro ou trazer alternativa.

## Estilo

- Curso completo com linguagem objetiva. Em conflito, conteúdo e didática vêm antes da concisão.
- Tratar o aluno por "você". Frases curtas, sem adjetivos de enfeite, sem emoji.
- Explicar todo termo técnico na primeira vez que aparece.
- Exemplos e exercícios sempre no contexto de trabalho do aluno.

## Formato

- Uma pasta por etapa (`nivel-1-fundamentos/`, `nivel-2-usuario-avancado/`, `ponte-python/`, ...), com `README.md`, um arquivo por módulo, `projeto.md` e `dados/`.
- Cada módulo segue as seções descritas no `README.md` da raiz, na mesma ordem.
- Todo exercício tem passos numerados, entregável e critério de conclusão.
- Todo projeto traz gabarito ou critérios de aprovação que o aluno consegue conferir sozinho.
- Etapas com código têm uma pasta `gabarito/` com as soluções de referência. Os geradores dos dados fictícios ficam fora do repositório.

## Regras

- Dados de exercício são sempre fictícios. Nunca copiar para o repositório nomes de clientes, feiras, pessoas ou números de documentos reais enviados pelo aluno; usar só a estrutura deles.
- Código e números de gabarito devem ser executados e conferidos antes de entrar no repositório.
- Fatos sujeitos a mudança (modelos, preços, planos, políticas, menus do app) devem ser conferidos na documentação oficial e trazer a data de referência. Recursos que não puderam ser testados no ambiente de escrita devem ser descritos a partir da documentação, com esse aviso ao aluno.
- Escrever uma etapa por vez e esperar a revisão do aluno antes da seguinte.
- Ao concluir uma etapa, atualizar a coluna "Situação" no `README.md` da raiz.

## Decisões do aluno

- Projeto dos níveis 4 e 5 (novembro de 2026): o projeto principal é o agente de relatórios, que recebe as exportações do CRM e entrega o rascunho do relatório mensal de e-mail ou do report pós-feira, com os números calculados por ferramentas e a lista de conferência. O agente de campanha (da base bruta ao e-mail e à landing page) fica como bônus opcional, fora da carga horária. A ementa já está atualizada.

- Conteúdos acrescentados à ementa (novembro de 2026, 168 h e 42 módulos): gráficos por código (P.8, já escrito), SQL mínimo dentro do 4.3, Skills em agentes no 4.4, geração do arquivo final e execução agendada no 4.5, busca em acervo próprio (4.8) e interface para o usuário final (5.6). O estudo de perfil de expositores fica no exercício do 4.2, fora do projeto.
- Ritmo de escrita (novembro de 2026): o aluno pediu para escrever os níveis 4 e 5 em sequência e revisar nível a nível depois. Isso substitui, para esses dois níveis, a regra de esperar a revisão antes da etapa seguinte.
- Padrão visual dos gráficos: âmbar `F59E0B` para a série em destaque, cinza `8A8A8A` para a comparação, texto em grafite, valores escritos nas marcas em destaque e uma tabela CSV ao lado de cada imagem. Sem dois eixos verticais.

## Pendências

- Nível 3: o ambiente de escrita não tinha chave da API. O código que chama a API foi escrito a partir da documentação, conferido contra o SDK `anthropic` 2.8 e executado contra um servidor simulado, que fica fora do repositório. Quando houver uma chave, executar os scripts de `nivel-3-desenvolvedor-api/gabarito/` e os exercícios, corrigir o que divergir e retirar os avisos de "não executado" do `README.md` do nível e dos arquivos do gabarito.
- Nível 4: o mesmo caso do Nível 3. Os agentes foram executados contra um servidor simulado; o agente do Agent SDK rodou de verdade uma vez (custo informado de US$ 0,36), com as credenciais do ambiente de escrita. Não rodar de novo nada que gaste créditos sem o aluno concordar. Quando houver uma chave, executar os agentes do gabarito e o projeto, corrigir o que divergir e retirar os avisos. Ficaram sem execução, escritos pela documentação: Claude Desktop com MCP local, GitHub Actions, Agendador de Tarefas do Windows, computer use e Voyage AI.
- Nível 5: o mesmo caso dos níveis 3 e 4. O agente de produção, os evals, os ataques, a página e a execução agendada foram executados contra um servidor simulado; as partes sem API têm 19 testes em `nivel-5-producao/gabarito/test_nivel5.py`. Ficaram sem execução, escritos pela documentação: chamadas por Bedrock, Vertex AI e Foundry, OpenTelemetry e login na página (`st.login`). Quando houver uma chave, rodar os evals e os ataques com o modelo real e conferir os textos que descrevem o comportamento esperado do modelo.
- Níveis 3, 4 e 5: aguardam a revisão do aluno.
