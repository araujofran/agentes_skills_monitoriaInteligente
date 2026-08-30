# Aprendizado 001 — Skills e transcrições de atendimentos bancários

Data: 30/08/2026

## Objetivo deste aprendizado

Entender como transformar a pasta `regras` em um processo reutilizável para analisar transcrições de atendimentos bancários, decidir entre uma ou várias skills e organizar entradas, processamento e resultados.

## Conceito central

Neste projeto existem quatro elementos diferentes:

- **Regras:** conhecimento permanente que define como o trabalho deve ser feito.
- **Transcrições:** dados variáveis, recebidos a cada novo atendimento ou lote.
- **Skill:** procedimento reutilizável que orienta o Codex a aplicar as regras corretamente.
- **Saídas:** análises, consolidações, planos e relatórios produzidos.

Uma forma simples de memorizar é:

```text
REGRAS + TRANSCRIÇÕES + SKILL = RESULTADOS PADRONIZADOS
```

As transcrições não devem ser colocadas dentro da skill. A skill contém o método; as transcrições são as entradas de cada execução.

## O que já existe na pasta `regras`

O projeto contém:

1. `1-promptAnaliseAtendimentos.txt`
   - Analisa cada transcrição individualmente.
   - Identifica participantes, classificação, experiência do cliente, comportamento, qualidade técnica, resolutividade, riscos, causa raiz, oportunidades e pontuação.
   - Exige que toda conclusão esteja baseada em evidências da conversa.

2. `2-promptAnaliseDetalhamentos.txt`
   - Não analisa transcrições diretamente.
   - Compara operadores usando o histórico consolidado das monitorias concluídas.
   - Identifica diferenças, pontos fortes, oportunidades e boas práticas.

3. `3-promptPlanoTreinamento.txt`
   - Não realiza novas monitorias.
   - Transforma resultados consolidados em um plano de treinamento e desenvolvimento.
   - Prioriza gargalos, módulos, atividades, indicadores e critérios de sucesso.

4. `4-promptRelatorioFechamento.txt`
   - Organiza a comunicação gerencial final.
   - Determina escrita simples, objetiva, visual e adequada para reuniões e e-mails.
   - Evita repetição de informações entre os blocos.

5. `PROMPT MASTER.docx`
   - Atua, em princípio, como documento coordenador do fluxo completo.
   - Antes da implantação definitiva, deve ser comparado com os quatro arquivos de texto para identificar repetições, contradições e regras adicionais.

## Recomendação: uma skill principal

Para o estágio atual do projeto, a melhor arquitetura é **uma skill principal chamada, por exemplo, `auditoria-atendimentos-bancarios`**.

Ela terá quatro módulos internos:

```text
Transcrições do lote
        ↓
Módulo 1 — Monitoria individual
        ↓
Resultados individuais validados
        ↓
Consolidação do lote
        ├───────────────┐
        ↓               ↓
Módulo 2            Módulo 3
Detalhamento        Treinamento
        └───────┬───────┘
                ↓
Módulo 4 — Relatório de fechamento
```

### Por que uma skill é melhor agora

- As quatro etapas fazem parte do mesmo processo de negócio.
- Os módulos 2, 3 e 4 dependem dos resultados produzidos anteriormente.
- Uma skill central consegue controlar a ordem de execução.
- Uma skill central impede que um relatório seja produzido antes da conclusão das monitorias.
- Uma skill central reduz o risco de misturar resultados de lotes diferentes.
- Uma skill central facilita um comando como: “processe integralmente o lote de agosto”.
- As regras extensas podem ficar em arquivos de referência, sem sobrecarregar o arquivo principal da skill.

O termo “subagente” existente em alguns prompts não obriga o uso de agentes separados. Ele pode representar apenas um papel especializado ou módulo interno. Agentes ou skills separados só devem ser adotados quando houver uma vantagem operacional clara.

## Estrutura sugerida para uma skill

```text
auditoria-atendimentos-bancarios/
├── SKILL.md
├── references/
│   ├── analise-atendimentos.md
│   ├── analise-detalhamentos.md
│   ├── plano-treinamento.md
│   ├── relatorio-fechamento.md
│   └── glossario-e-criterios.md
├── templates/
│   ├── analise-individual.md
│   ├── consolidado.md
│   ├── plano-treinamento.md
│   └── relatorio-final.md
└── scripts/
    ├── validar-entradas.ps1
    ├── criar-estrutura-lote.ps1
    └── validar-resultados.ps1
```

### Função de cada parte

- `SKILL.md`: explica quando usar a skill, quais entradas aceitar, a ordem das etapas e as restrições obrigatórias.
- `references/`: armazena as regras completas e detalhadas.
- `templates/`: padroniza o formato das entregas.
- `scripts/`: automatiza verificações mecânicas, nomes de arquivos e estrutura de pastas.

O `SKILL.md` deve ser curto e funcionar como um coordenador. Ele não precisa repetir integralmente os quatro prompts extensos.

## Exemplo resumido do conteúdo do `SKILL.md`

```markdown
---
name: auditoria-atendimentos-bancarios
description: Analisa transcrições bancárias individualmente, consolida resultados e produz comparativos, treinamento e relatório de fechamento.
---

# Auditoria de atendimentos bancários

## Quando usar

Use quando o usuário solicitar monitoria, auditoria, consolidação,
comparação de operadores, plano de treinamento ou relatório gerencial
baseado em transcrições de atendimentos bancários.

## Fluxo completo

1. Validar o lote e os formatos de entrada.
2. Preservar os arquivos originais.
3. Aplicar a referência de análise individual a cada transcrição.
4. Validar evidências, notas e campos obrigatórios.
5. Consolidar somente análises aprovadas.
6. Executar detalhamento e treinamento sobre o consolidado.
7. Produzir o relatório de fechamento.
8. Executar a validação final antes da entrega.

## Restrições

- Não inventar fatos.
- Não completar lacunas com conhecimento externo.
- Marcar fatos ausentes como “não evidenciado”.
- Não misturar lotes.
- Não alterar as transcrições originais.
- Não reproduzir dados pessoais desnecessários nas saídas.
```

## Quando usar várias skills

O projeto poderá ser dividido quando as etapas começarem a ser usadas de maneira realmente independente.

Exemplos:

- Uma equipe realiza apenas monitorias individuais.
- Outra equipe recebe consolidados prontos e produz treinamento.
- O relatório gerencial é produzido em periodicidade diferente.
- Cada etapa possui responsáveis, permissões ou calendários diferentes.
- O volume exige processamento independente ou paralelo.
- As regras de uma etapa mudam frequentemente sem afetar as demais.

Nesse cenário, a estrutura poderia ter cinco skills:

```text
skills/
├── auditoria-bancaria-orquestrador/
│   └── SKILL.md
├── monitoria-individual/
│   └── SKILL.md
├── detalhamento-operadores/
│   └── SKILL.md
├── plano-treinamento-operacional/
│   └── SKILL.md
└── relatorio-fechamento-gerencial/
    └── SKILL.md
```

### Responsabilidade das várias skills

#### 1. `monitoria-individual`

Entrada:

- Uma ou mais transcrições.

Saída:

- Avaliação individual estruturada de cada atendimento.
- Pontuação, evidências, riscos, causa raiz e oportunidades.

Proibição:

- Não comparar operadores.
- Não criar plano de treinamento consolidado.

#### 2. `detalhamento-operadores`

Entrada:

- Base consolidada de monitorias concluídas e validadas.

Saída:

- Comparativo entre operadores elegíveis.
- Pontos fortes, diferenças, oportunidades e práticas replicáveis.

Proibição:

- Não ler transcrições para refazer avaliações.
- Não alterar notas individuais.

#### 3. `plano-treinamento-operacional`

Entrada:

- Consolidado oficial das monitorias.
- Oportunidades e desvios validados.

Saída:

- Plano de treinamento com prioridades, módulos, atividades, indicadores e critérios de sucesso.

Proibição:

- Não inventar necessidades de treinamento.
- Não recalcular avaliações.

#### 4. `relatorio-fechamento-gerencial`

Entrada:

- Resultados finais das etapas anteriores.

Saída:

- Relatório executivo claro e sem repetições.

Proibição:

- Não criar fatos ou indicadores novos.
- Não mudar conclusões aprovadas.

#### 5. `auditoria-bancaria-orquestrador`

Entrada:

- Identificação do lote.
- Escopo solicitado pelo usuário.

Responsabilidade:

- Verificar quais etapas devem ser executadas.
- Chamar ou orientar o uso das skills especializadas na ordem correta.
- Garantir que todas usem o mesmo lote.
- Impedir que uma etapa execute sem os pré-requisitos.
- Fazer a validação final das entregas.

## Comparação entre as duas opções

| Critério | Uma skill | Várias skills |
|---|---|---|
| Simplicidade inicial | Maior | Menor |
| Controle da sequência | Mais fácil | Exige orquestrador |
| Uso independente das etapas | Limitado | Excelente |
| Manutenção por equipes diferentes | Mais difícil | Mais fácil |
| Risco de misturar lotes | Menor | Maior sem controles |
| Adequação ao projeto atual | Recomendada | Evolução futura |

## Decisão recomendada

Começar com:

```text
1 skill principal
4 módulos internos
1 conjunto de referências
1 estrutura padronizada de entrada e saída
```

Somente dividir em várias skills quando houver necessidade real de executar, versionar ou administrar cada etapa separadamente.

Essa abordagem evita criar complexidade antes de o fluxo completo estar validado.

## Organização dos arquivos do projeto

```text
estudando/
├── regras/
├── mentoria/
├── entradas/
│   └── lote-AAAA-MM/
├── saidas/
│   └── lote-AAAA-MM/
└── skills/
    └── auditoria-atendimentos-bancarios/
```

Para cada lote:

```text
entradas/lote-AAAA-MM/
├── atendimento-001.txt
├── atendimento-002.txt
└── atendimento-003.txt

saidas/lote-AAAA-MM/
├── analises-individuais/
├── consolidado/
├── comparativo-operadores/
├── plano-treinamento/
└── relatorio-fechamento/
```

## Formas de fornecer as transcrições

### Colocar na pasta do projeto

É o método recomendado para lotes recorrentes. Ele oferece organização, rastreabilidade e separação entre entrada e saída.

Exemplo de solicitação:

> Use a skill de auditoria de atendimentos bancários para processar as transcrições de `entradas/lote-2026-08`. Preserve os originais e salve os resultados em `saidas/lote-2026-08`.

### Anexar diretamente na conversa

É adequado para uma análise pontual ou para poucos arquivos.

Exemplo de solicitação:

> Use a skill de auditoria bancária para analisar as transcrições anexadas.

Mesmo quando os arquivos são anexados, a skill continua sendo a regra permanente e os anexos continuam sendo entradas temporárias.

## Proteção dos dados bancários

As transcrições podem conter CPF, conta, agência, telefone, endereço, dados de cartão, valores, movimentações e elementos de autenticação.

O fluxo deve:

- Preservar os arquivos originais sem alterações.
- Trabalhar apenas com arquivos autorizados.
- Evitar pesquisas externas usando conteúdo das transcrições.
- Mascarar dados pessoais quando eles não forem necessários para a avaliação.
- Não reproduzir CPF, conta ou cartão nos relatórios.
- Citar somente os trechos indispensáveis como evidência.
- Manter lotes separados.
- Identificar transcrições incompletas, corrompidas ou sem participantes distinguíveis.
- Registrar qual arquivo originou cada análise.
- Validar com jurídico e segurança as políticas de LGPD, sigilo bancário, retenção e descarte.

Exemplo:

```text
Antes: Meu CPF é 123.456.789-00 e minha conta é 12345-6.
Depois: Meu CPF é [CPF_MASCARADO] e minha conta é [CONTA_MASCARADA].
```

## Fluxo operacional recomendado

```text
Receber o lote
      ↓
Validar formatos e nomes
      ↓
Detectar ou mascarar dados pessoais
      ↓
Executar análises individuais
      ↓
Validar evidências e pontuações
      ↓
Consolidar resultados aprovados
      ↓
Produzir detalhamento de operadores
      ↓
Produzir plano de treinamento
      ↓
Produzir relatório de fechamento
      ↓
Executar controle de qualidade final
```

## Regra para os próximos aprendizados

Cada novo aprendizado da mentoria deverá ser salvo como um arquivo separado dentro da pasta `mentoria`.

Padrão sugerido:

```text
001-skills-e-transcricoes-bancarias.md
002-nome-do-proximo-aprendizado.md
003-outro-aprendizado.md
```

Não sobrescrever aprendizados anteriores. Quando um assunto evoluir significativamente, criar um novo arquivo e mencionar o número do aprendizado anterior relacionado.

## Referências oficiais

- OpenAI Docs — Skills: https://developers.openai.com/api/reference/go/resources/skills
- OpenAI Docs — ambientes podem receber uma lista de skills: https://developers.openai.com/api/reference/cli/resources/containers/methods/create
- OpenAI Docs — upload de arquivos: https://developers.openai.com/api/reference/typescript/resources/files/methods/create

