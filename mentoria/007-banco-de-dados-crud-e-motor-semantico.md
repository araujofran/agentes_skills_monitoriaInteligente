# Aprendizado 007 — Banco de dados, CRUD e motor semântico

Data: 30/08/2026

## Banco local

Foi criado um banco SQLite em `data/auditoria.db` com três tabelas:

- `transcripts`: original, cópia mascarada, metadados, observações e status;
- `analyses`: resultados heurísticos ou semânticos, modelo, status e erros;
- `audit_events`: histórico de criação, edição, análise e exclusão.

Uploads repetidos são reconhecidos por SHA-256 e não criam duplicatas.

## CRUD

A aba `Banco de dados e CRUD` permite:

- criar registros por upload;
- consultar transcrições mascaradas e metadados;
- visualizar o original mediante confirmação;
- editar nome, observações e status;
- excluir uma análise;
- excluir transcrição e análises relacionadas;
- consultar o histórico operacional.

## Motor semântico

Foi integrado o SDK oficial da OpenAI com Responses API e Structured Outputs.

O fluxo envia somente a cópia mascarada e usa `store=False`. A resposta é validada por JSON Schema, deve conter os 25 critérios e as sete inaderências e só depois libera o cálculo determinístico.

Modelos disponíveis na interface:

- `gpt-5.6-luna`;
- `gpt-5.6-terra`;
- `gpt-5.6-sol`.

## Chave

A chave é carregada de `openai_api_key.txt`, arquivo local ignorado pelo controle de versão. Ela não é exibida na interface nem gravada no SQLite.

