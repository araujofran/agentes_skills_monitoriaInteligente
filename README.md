# Quality Intelligence — Monitoria Bancária Inteligente

POC de auditoria de atendimentos bancários que transforma transcrições em avaliações
rastreáveis de qualidade, experiência do cliente, risco, causa raiz e desenvolvimento
do operador.

O sistema combina extração determinística por Regex, processamento heurístico de
linguagem, análise semântica com LLM, contratos especializados em Skills, cálculo
local de scores e persistência SQLite. Nenhum relatório real é publicado antes da
conclusão da Inteligência Integrada.

> **Status:** prova de conceito funcional para uso local. Antes de uso produtivo,
> implemente autenticação, gestão formal de segredos, política de retenção, controle
> de acesso e validação com Compliance/LGPD.

## Visão do produto

A POC foi desenhada para responder cinco perguntas:

1. O operador conduziu corretamente o atendimento?
2. O problema do cliente foi resolvido?
3. Qual foi o esforço e a fricção da jornada?
4. A falha pertence à pessoa, ao processo, à plataforma ou à política?
5. Quais evidências sustentam cada conclusão?

O Prompt 1 permanece como fonte soberana para códigos, pesos, inaderências, fórmulas
e estrutura oficial do relatório. A LLM interpreta o contexto, mas não controla o
cálculo final.

## Capacidades

- Upload individual ou em lote de arquivos TXT e Markdown.
- Mascaramento de CPF, telefone, e-mail e outros identificadores antes da LLM.
- Extração de protocolo, turnos, participantes e sinais contextuais.
- Avaliação completa dos 25 critérios e 7 inaderências do Prompt 1.
- Separação entre Score do Operador e Score da Experiência.
- Conselho especializado de Qualidade, CX, Causa Raiz, Risco e Coaching.
- Storytelling contextual com narrativa, timeline e âncoras textuais.
- Travas determinísticas de completude, penalidade, coerência e evidência.
- Persistência integral em SQLite com histórico de operações.
- CRUD de transcrições e análises.
- Painel dinâmico reconstruído a partir do atendimento selecionado.
- Logs estruturados sem registrar o conteúdo integral da transcrição.
- Testes automatizados, lint e validação formal das Skills.

## Arquitetura da inteligência

```text
Transcrição
    │
    ▼
Mascaramento de dados pessoais
    │
    ├── Regex ───────► metadados e padrões exatos
    └── NLP heurístico ► turnos, sinais e evidências candidatas
                         │
                         ▼
                Orquestrador de Auditoria
                         │
       ┌─────────────────┼─────────────────┐
       ▼                 ▼                 ▼
  Qualidade/CX     RCA/Risco/Coach    Prompt 1 + Skills
       └─────────────────┼─────────────────┘
                         ▼
                  LLM + JSON estrito
                         │
                         ▼
        Validação e cálculo determinístico local
                         │
             ┌───────────┴───────────┐
             ▼                       ▼
     Storytelling contextual     SQLite + CRUD
```

### Regra de publicação

Regex e NLP são sensores; a LLM é a camada adjudicadora; o código local é a camada
de controle. Para uploads reais, a aplicação bloqueia score e relatório enquanto a
análise integrada não terminar. Falha técnica é registrada como falha, nunca como
parecer de auditoria.

## Agentes e Skills

| Componente | Responsabilidade | Skill |
|---|---|---|
| Orquestrador | Coordena preparação, LLM, validação, cálculo e persistência | `banking-audit-orchestrator` |
| Extrator Regex/NLP | Produz metadados, turnos, sinais e evidências candidatas | `banking-evidence-extractor` |
| Auditor de Qualidade | Adjudica os critérios oficiais de monitoria | `banking-quality-auditor` |
| Analista de CX | Interpreta esforço, fricção, humor e recontato | `banking-cx-analyst` |
| Especialista em Causa Raiz | Separa Pessoa, Processo, Plataforma e Política | `banking-root-cause` |
| Risco & Compliance | Avalia inaderências e riscos regulatórios | `banking-risk-compliance` |
| Coach de Treinamento | Converte achados em desenvolvimento justo | `banking-training-coach` |
| Storytelling Agent | Produz narrativa e timeline do atendimento selecionado | `banking-storytelling` |

As Skills ficam em [`skills/`](skills/). Cada pasta possui um `SKILL.md` e os
metadados de interface em `agents/openai.yaml`. Na execução, seus contratos são
enviados junto com a transcrição mascarada e os sinais Regex/NLP.

Os “agentes” são perspectivas especializadas de uma mesma execução estruturada. Essa
decisão reduz custo, latência e contradições entre chamadas independentes.

## Stack

- Python 3.12+
- Streamlit
- OpenAI Responses API com Structured Outputs
- SQLite
- Pandas
- Structlog
- Pytest, Ruff e PyYAML

## Instalação

### 1. Criar o ambiente virtual

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Instalar dependências

```powershell
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

### 3. Configurar a chave OpenAI

Crie localmente o arquivo `openai_api_key.txt` na raiz do projeto e coloque apenas a
chave da API. Esse arquivo está no `.gitignore` e não deve ser enviado ao Git.

Para produção, substitua o TXT por um gerenciador de segredos.

### 4. Executar

```powershell
python -m streamlit run app_auditoria_daycoval.py --server.port 8765
```

Acesse [http://localhost:8765](http://localhost:8765).

## Como usar

1. Abra **Central de auditoria**.
2. Carregue uma ou mais transcrições em TXT ou Markdown.
3. Confira o mascaramento e os sinais de Regex/NLP.
4. Selecione o modelo semântico.
5. Execute **Inteligência Integrada — Regex + NLP + LLM**.
6. Aguarde a adjudicação, validação e persistência.
7. Consulte o relatório de 14 blocos e o conselho especializado.
8. Em **Banco de dados e CRUD → Análises**, selecione o registro e clique em
   **Abrir painel dinâmico deste atendimento**.

Na aba **Agentes e Skills**, a aplicação separa:

- saúde atual das dependências;
- disponibilidade de cada agente;
- resultado da última execução.

Assim, “pronto”, “executando”, “concluído” e “falhou” não são apresentados como se
fossem o mesmo estado.

## Dados e persistência

O banco local é criado em `data/auditoria.db` com três grupos de registros:

- `transcripts`: original, cópia mascarada, metadados, status e hash;
- `analyses`: motor, modelo, status, resultado JSON e erro técnico;
- `audit_events`: histórico de criação, atualização e exclusão.

Uploads repetidos são vinculados pelo SHA-256 do conteúdo. O banco, logs e
transcrições locais são ignorados pelo Git.

## Segurança e privacidade

- A LLM recebe somente a cópia mascarada.
- Regex/NLP e contratos das Skills também são enviados como contexto.
- A chamada utiliza `store=False`.
- A chave não é salva no SQLite.
- O conteúdo completo da transcrição não é escrito nos logs estruturados.
- O painel contextual usa o `result_json` e o `transcript_id` do registro escolhido.
- Casos pedagógicos não podem preencher lacunas de atendimentos reais.

Esta POC não substitui avaliação jurídica, regulatória ou de segurança da informação.

## Qualidade e testes

```powershell
python -m pytest -q
ruff check app_auditoria_daycoval.py semantic_engine.py audit_database.py
```

Para validar uma Skill:

```powershell
python C:\Users\SEU_USUARIO\.codex\skills\.system\skill-creator\scripts\quick_validate.py skills\banking-storytelling
```

Os testes cobrem mascaramento, reconhecimento de participantes, extração de
evidências, bloqueio de score provisório, cálculo, banco e contrato semântico.

## Estrutura do projeto

```text
.
├── app_auditoria_daycoval.py   # interface e pipeline principal
├── semantic_engine.py          # Responses API e contrato JSON
├── audit_database.py           # SQLite e CRUD
├── logging_config.py           # logs estruturados e rotação
├── REGRAS/                     # prompts oficiais do domínio
├── skills/                     # oito Skills especializadas
├── mentoria/                   # aprendizados incrementais do projeto
├── test_*.py                   # testes automatizados
├── requirements.txt            # dependências de execução
└── requirements-dev.txt        # ferramentas de desenvolvimento
```

## Limitações atuais

- Execução local e para um único ambiente operacional.
- Sem autenticação ou perfis de acesso.
- Sem fila assíncrona para grandes lotes.
- SQLite não é indicado para alta concorrência.
- Qualidade final depende da clareza da transcrição e da validação do Prompt 1.
- Custos e limites da OpenAI API precisam ser monitorados.

## Roadmap sugerido

- Autenticação e autorização por perfil.
- Cofre de segredos e rotação de chaves.
- PostgreSQL e migrações versionadas.
- Fila assíncrona com progresso por atendimento.
- Avaliações humanas e fluxo de aprovação.
- Métricas agregadas por produto, canal, causa raiz e período.
- Exportação PDF/Excel e trilha formal de auditoria.
- Avaliação automática da qualidade da LLM com dataset de referência.
- Política configurável de retenção e anonimização.

## Uso responsável

O sistema apoia decisões de monitoria; não deve tomar decisões disciplinares ou
regulatórias sem revisão humana e governança adequada. Evidência, contexto e separação
entre falha humana e falha sistêmica devem prevalecer sobre automação cega.
