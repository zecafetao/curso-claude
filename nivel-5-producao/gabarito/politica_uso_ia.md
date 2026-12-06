# Política de uso de IA no tratamento de dados de clientes — Agência Modelo

Solução de referência do exercício do módulo 5.5. A Agência Modelo é fictícia. Este texto é um modelo para estudo e não substitui o parecer do jurídico e do encarregado de dados da sua empresa. Referências de produto e de norma: dezembro de 2026.

Versão 1.0 · Aprovada por: diretoria e encarregado de dados · Próxima revisão: dezembro de 2027

## 1. Objetivo e alcance

Esta política define como a equipe usa ferramentas de inteligência artificial (IA) no trabalho com dados dos clientes da agência, organizadores de feiras de negócios, e dos contatos desses clientes: visitantes, expositores, compradores e inscritos.

Vale para todas as pessoas da agência e para prestadores de serviço, em qualquer ferramenta de IA: o app Claude, o Claude Code, a API da Anthropic, os agentes construídos pela equipe e ferramentas de outros fornecedores.

## 2. Princípios

1. **Necessidade.** Só vai para uma ferramenta de IA o dado necessário para a tarefa. Contagens antes de linhas; colunas necessárias antes da base inteira.
2. **Contas da empresa.** Dados de clientes só entram em contas contratadas pela agência, com contrato de tratamento de dados. Nunca em contas pessoais.
3. **Revisão humana.** Nenhum resultado de IA chega a um cliente ou a um contato sem revisão de uma pessoa da equipe.
4. **Números por código.** Indicadores de relatórios são calculados por programas conferidos, e não escritos pelo modelo.
5. **Transparência.** O cliente sabe que a agência usa IA, em que etapas e com que revisão.

## 3. Classificação dos dados e onde cada um pode ir

| Classe | Exemplos | App Claude em conta individual | App Claude em plano de empresa (Team ou Enterprise) | API da agência e agentes da equipe |
| --- | --- | --- | --- | --- |
| Público | Notícias, dados do IBGE, sites de associações | Permitido | Permitido | Permitido |
| Interno, sem dados pessoais | Briefings, layouts, scripts, guias de tom | Permitido | Permitido | Permitido |
| De cliente, sem dados pessoais | Indicadores de campanha, funil em contagens, exportações de desempenho por disparo, lista de empresas expositoras (exceto empresários individuais, que identificam o dono) | Não | Permitido | Permitido |
| Pessoal comum | Nome, e-mail, telefone, cargo e empresa de contatos | Não | Só com aprovação do encarregado, para tarefa definida | Só o campo necessário, sem identificadores, como o cargo para classificação |
| Pessoal sensível (LGPD, art. 5º, II) | Saúde, religião, opinião política, dado biométrico | Não | Não | Não |

Regras complementares:

- Bases com dados pessoais ficam fora das pastas de projeto abertas no Claude Code. Os scripts as leem; a conversa não.
- Um agente da equipe só ganha uma ferramenta que devolva linhas de contatos com aprovação do encarregado e registro neste documento.
- Plataformas de terceiros com conexão ao Claude (conectores, servidores MCP) seguem a mesma tabela, pela classe do dado que trazem.

## 4. Anonimização e pseudonimização

Antes de usar um dado pessoal em uma ferramenta de IA, a equipe aplica, nesta ordem de preferência:

1. **Agregação.** Substituir as linhas por contagens e taxas.
2. **Remoção.** Tirar as colunas que identificam a pessoa: nome, e-mail, telefone, CPF, CNPJ de empresário individual.
3. **Generalização.** Trocar valores exatos por faixas: cidade por UF, data por mês.
4. **Pseudonimização.** Trocar o identificador por um código, guardando a tabela de correspondência fora da ferramenta de IA.

Dado anonimizado, que não permite identificar a pessoa por meios razoáveis, não é dado pessoal para a LGPD (art. 12). Dado pseudonimizado continua sendo dado pessoal, porque a correspondência existe. Na dúvida, trate como pessoal.

## 5. Revisão humana

| Resultado | Quem revisa | O que confere | Registro |
| --- | --- | --- | --- |
| Rascunho de relatório (agente de relatórios) | Analista responsável pela conta | Lista de conferência dos números, leituras, ressalvas | Data e nome no controle de entregas |
| Base tratada para importação | Analista de CRM | Arquivo de revisão das áreas, rejeições e avisos | Antes de cada importação |
| E-mail e landing page | Analista e cliente | Lista de 15 itens do e-mail, formulário e consentimento | Aprovação do cliente por escrito |
| Estudo de mercado | Analista responsável | Cada número na fonte original | Tabela de conferência anexa |

Nenhum agente da equipe tem ferramenta que envie, importe, publique ou apague. Essas ações são feitas por uma pessoa, depois da revisão.

## 6. Responsabilidades

| Papel | Responsabilidade |
| --- | --- |
| Diretoria | Aprovar esta política e os contratos com fornecedores de IA |
| Encarregado de dados | Aprovar exceções da seção 3, manter o registro das operações de tratamento, conduzir incidentes |
| Responsável pela ferramenta (agentes da equipe) | Guardar as chaves da API, configurar limites de gasto e de uso por pessoa, rodar os evals e os testes de segurança antes de cada mudança, manter os registros de execução |
| Jurídico | Contratos com clientes e fornecedores, transferência internacional de dados |
| Cada pessoa da equipe | Seguir esta política, usar só contas da agência, revisar o que entrega, comunicar incidentes |

## 7. Contratos e transferência internacional

- A Anthropic processa os dados em infraestrutura fora do Brasil. Para clientes comerciais (API e planos de empresa), o tratamento segue os termos comerciais e o adendo de tratamento de dados (*Data Processing Addendum*) da Anthropic. Pela documentação de dezembro de 2026, a API não usa o conteúdo para treinar modelos e não guarda por padrão o conteúdo das chamadas, com exceções: alguns modelos, como o Fable, exigem 30 dias; o processamento em lote guarda 29 dias; arquivos enviados ficam até serem apagados; conteúdo sinalizado por violação de política pode ser guardado por até 2 anos.
- A transferência internacional de dados pessoais segue a LGPD (art. 33) e o Regulamento de Transferência Internacional da ANPD (Resolução CD/ANPD nº 19/2024), que exige as cláusulas-padrão contratuais aprovadas pela ANPD, sem alteração, desde agosto de 2025. Cabe ao jurídico confirmar que os contratos com os fornecedores de IA as atendem.
- Os contratos com os clientes informam o uso de fornecedores de IA como operadores de dados.

## 8. Retenção

| Registro | Prazo | Onde |
| --- | --- | --- |
| Registros de execução dos agentes (sem conteúdo) | 12 meses | Pasta de registros da ferramenta |
| Pastas temporárias com exportações | Apagadas ao fim de cada execução | Computador que roda a ferramenta |
| Rascunhos e apresentações | Pelo prazo do contrato com o cliente | Pasta do cliente |
| Conversas no app em plano de empresa | Conforme a configuração de retenção da organização | Administração do plano |

## 9. Incidentes

Incidente é qualquer acesso, envio ou exposição indevida de dados pessoais, inclusive colar uma base em uma conta pessoal ou um agente gravar dados de contatos em um registro.

1. Quem perceber comunica o encarregado no mesmo dia.
2. O encarregado avalia o risco aos titulares e registra o incidente.
3. Se o incidente puder causar risco ou dano relevante, o controlador comunica a ANPD e os titulares em três dias úteis, contados de quando soube que dados pessoais foram afetados (Regulamento de Comunicação de Incidente de Segurança, Resolução CD/ANPD nº 15/2024). Quando a agência atua como operadora, comunica o cliente controlador imediatamente, para que ele cumpra o prazo.

## 10. Transparência e autoria

- Relatórios feitos com apoio de IA trazem nas notas metodológicas uma frase sobre o uso: o que foi calculado por código, o que foi redigido com IA e o que foi revisado.
- A autoria das entregas é da agência. A IA é ferramenta, não autora.

## 11. Treinamento e revisão

- Toda pessoa da equipe lê esta política ao entrar e confirma por escrito.
- A política é revista uma vez por ano, ou antes, quando um fornecedor mudar os termos ou uma norma da ANPD mudar.
