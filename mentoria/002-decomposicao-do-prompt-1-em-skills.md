# Aprendizado 002 — Decomposição do Prompt 1 em skills

Data: 30/08/2026

Relacionado ao aprendizado `001-skills-e-transcricoes-bancarias.md`.

## Pergunta central

Quantas skills podem ser criadas a partir do arquivo `regras/1-promptAnaliseAtendimentos.txt` e como aplicar regex, NLP e análise semântica dentro delas?

## Resposta direta

O Prompt 1 permite criar muitas skills pequenas, mas isso produziria fragmentação excessiva. A divisão recomendada é:

```text
4 skills especializadas
+
1 skill orquestradora opcional
=
5 skills no fluxo completo
```

As quatro skills especializadas são:

1. `preparar-transcricao-bancaria`
2. `extrair-evidencias-atendimento`
3. `avaliar-monitoria-atendimento`
4. `gerar-relatorio-monitoria`

A quinta é:

5. `orquestrar-monitoria-bancaria`

Ela coordena as anteriores, mas não refaz o trabalho delas.

## Visão do fluxo

```text
Arquivo recebido
      ↓
[1] Preparar transcrição
    Regex + normalização + mascaramento
      ↓
Transcrição limpa, segmentada e rastreável
      ↓
[2] Extrair evidências
    NLP + semântica + localização dos trechos
      ↓
Mapa de evidências
      ↓
[3] Avaliar monitoria
    Regras + semântica + cálculo determinístico
      ↓
Resultado estruturado e validado
      ↓
[4] Gerar relatório
    NLP de geração + layout + validações
      ↓
Relatório de 14 blocos

[5] Orquestrador acompanha todo o fluxo
```

## Diferença entre regex, NLP e semântica

### Regex

Regex encontra padrões literais na escrita.

É boa para localizar:

- CPF;
- telefone;
- protocolo;
- datas;
- horários;
- números de conta;
- identificadores;
- saudações padronizadas;
- termos proibidos muito específicos;
- campos obrigatórios vazios;
- valores fora de um conjunto permitido.

Regex não compreende intenção, ironia, contexto ou qualidade do atendimento.

Exemplo:

```regex
\b\d{3}\.\d{3}\.\d{3}-\d{2}\b
```

Esse padrão pode localizar um CPF formatado. Ele não confirma que o número é realmente um CPF válido nem explica por que foi mencionado.

### NLP

NLP, ou Processamento de Linguagem Natural, trabalha com a estrutura da linguagem.

Pode ajudar a:

- separar falas do cliente e do atendente;
- identificar perguntas e respostas;
- reconhecer entidades, como produto, canal e motivo;
- detectar negações;
- identificar repetição de informações;
- localizar promessas, prazos e próximos passos;
- reconhecer mudanças de assunto;
- resumir a conversa preservando os fatos;
- identificar trechos candidatos a evidência.

### Semântica

Análise semântica interpreta o significado do trecho dentro do contexto.

Pode ajudar a decidir se:

- um pedido de desculpas foi adequado ao problema;
- houve acolhimento ou apenas uma frase mecânica;
- o cliente precisou repetir a solicitação;
- o atendente realmente confirmou o entendimento;
- a resposta resolveu a necessidade;
- houve promessa diferente da entrega;
- o humor mudou ao longo da conversa;
- existe risco de recontato;
- uma falha pertence à pessoa, ao processo, à plataforma ou à política;
- a conclusão possui suporte nas evidências.

## Princípio de uso combinado

```text
Regex detecta o padrão.
NLP organiza a linguagem.
Semântica interpreta o significado.
As regras do Prompt 1 tomam a decisão final.
```

Exemplo:

```text
Cliente: Eu já expliquei isso três vezes. Só quero saber quando o valor volta.
```

- Regex pode localizar a expressão `três vezes`.
- NLP identifica uma declaração de repetição e uma pergunta sobre prazo.
- Semântica interpreta alto esforço, possível falha de compreensão e ausência anterior de resposta clara.
- A regra da monitoria define quais critérios podem receber `Não`, `Parcial` ou outra classificação.

## Skill 1 — `preparar-transcricao-bancaria`

### Objetivo

Preparar o arquivo para análise sem modificar o original.

### Entrada

- Transcrição em `.txt`, `.docx`, `.csv` ou outro formato autorizado.
- Nome ou identificador do arquivo.

### Saída

- Texto normalizado.
- Falas separadas por participante.
- Linhas ou turnos numerados.
- Dados pessoais mascarados na cópia de trabalho.
- Relatório de qualidade da entrada.

### Aplicação de regex

Usar regex principalmente para mascaramento e validação mecânica.

Exemplos iniciais, que precisam ser testados com os formatos reais do banco:

```regex
# CPF formatado
\b\d{3}\.\d{3}\.\d{3}-\d{2}\b

# CPF sem pontuação — usar somente em contexto controlado
\b\d{11}\b

# Telefone brasileiro comum
(?<!\d)(?:\+?55\s*)?(?:\(?\d{2}\)?\s*)?9?\d{4}[-\s]?\d{4}(?!\d)

# Protocolo quando há um rótulo textual
(?i)\bprotocolo\s*[:#-]?\s*([A-Z0-9.-]{5,})\b

# Data no formato dia/mês/ano
\b(?:0?[1-9]|[12]\d|3[01])/(?:0?[1-9]|1[0-2])/(?:19|20)\d{2}\b

# Horário
\b(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?\b
```

### Cuidado com falso positivo

O padrão `\b\d{11}\b` também pode encontrar outros identificadores. Portanto:

- não substituir automaticamente no arquivo original;
- preferir contexto, como `CPF`, `documento` ou `cadastro`;
- sinalizar ocorrências ambíguas para validação;
- manter uma cópia de trabalho mascarada;
- nunca expor o valor capturado no relatório.

### Aplicação de NLP

- Reconhecer rótulos como `Cliente:`, `Atendente:` e variações.
- Separar turnos de fala.
- Detectar trechos sem participante identificável.
- Identificar falas truncadas e sobreposição, quando representadas no texto.
- Preservar a ordem cronológica.

### Regras essenciais da skill

- Não corrigir o sentido da fala.
- Não reescrever a transcrição como se fosse o original.
- Não completar palavras ausentes.
- Marcar ruídos como `[INAUDÍVEL]` ou conforme a marcação existente.
- Gerar rastreabilidade entre o texto preparado e a linha original.

### Estrutura sugerida

```text
preparar-transcricao-bancaria/
├── SKILL.md
├── references/
│   ├── formatos-de-entrada.md
│   └── politica-de-mascaramento.md
└── scripts/
    ├── normalizar_transcricao.py
    └── validar_entrada.py
```

Regex repetitiva e determinística deve ficar preferencialmente nos scripts, acompanhada de testes com exemplos válidos, inválidos e ambíguos.

## Skill 2 — `extrair-evidencias-atendimento`

### Objetivo

Transformar a transcrição preparada em um mapa estruturado de evidências, sem atribuir pontuação final.

### Entrada

- Transcrição preparada e numerada.

### Saída

Um conjunto de evidências candidatas contendo:

- código ou tema relacionado;
- participante;
- linha inicial e final;
- trecho exato;
- interpretação limitada;
- grau de suficiência;
- possíveis contradições.

Exemplo:

```json
{
  "tema": "proximos_passos",
  "participante": "atendente",
  "linhas": [48, 50],
  "trecho": "O prazo é de cinco dias úteis e você receberá uma confirmação por e-mail.",
  "interpretacao": "Informa prazo e forma de acompanhamento.",
  "suficiencia": "forte"
}
```

### Aplicação de NLP

- Identificar atos de fala: pergunta, resposta, promessa, orientação e confirmação.
- Reconhecer entidades: prazo, produto, canal, protocolo e motivo do contato.
- Detectar negação: `não informei`, `não recebi`, `não consigo`.
- Detectar repetição sem depender apenas de palavras idênticas.
- Relacionar pergunta do cliente à resposta posterior do atendente.
- Identificar mudança de sentimento ao longo dos turnos.

### Aplicação semântica

- Distinguir desculpa genuína de expressão automática.
- Verificar se a resposta é pertinente à pergunta.
- Identificar se o atendente validou o entendimento com outras palavras.
- Diferenciar repetição necessária de repetição causada por falha no atendimento.
- Avaliar se uma promessa possui prazo, condição e próximo passo.
- Localizar evidências contrárias à hipótese inicial.

### Regra de evidência

Toda evidência deve apontar para a transcrição. A skill não deve produzir fatos que não possam ser reencontrados no arquivo.

Use três estados:

```text
Evidência suficiente
Evidência parcial
Não foi localizada evidência suficiente
```

### Estrutura sugerida

```text
extrair-evidencias-atendimento/
├── SKILL.md
└── references/
    ├── taxonomia-de-evidencias.md
    ├── atos-de-fala.md
    └── exemplos-limite.md
```

## Skill 3 — `avaliar-monitoria-atendimento`

### Objetivo

Aplicar os critérios do Prompt 1, classificar cada item, calcular as notas e produzir o resultado técnico estruturado.

### Entrada

- Transcrição preparada.
- Mapa de evidências.
- Matriz oficial de critérios, pesos e penalidades.

### Saída

- Todos os campos obrigatórios preenchidos.
- Classificação e evidência de cada critério.
- Score do operador.
- Score de experiência separado.
- Resolutividade, esforço, humor e recontato.
- Riscos, responsabilidade e causa raiz.
- Resultado estruturado para o relatório.

### Aplicação semântica

A semântica apoia os critérios que dependem de contexto:

- acolhimento;
- empatia;
- clareza;
- objetividade;
- sondagem;
- compreensão;
- resolutividade;
- fricção;
- humor;
- risco de recontato;
- causa raiz;
- responsabilidade.

### Aplicação de regras determinísticas

O cálculo matemático não deve ser deixado apenas para geração linguística.

Um script deve:

- validar valores permitidos;
- aplicar pesos e fatores;
- aplicar penalidades;
- aplicar bonificações;
- limitar notas ao intervalo definido;
- manter Score Operador e Score Experiência separados;
- recalcular o total a partir dos campos;
- informar divergências.

Exemplo de enumeração validada:

```text
Sim
Não
Parcial
Não Aplicável
```

Exemplo de regex para validar exatamente um valor permitido:

```regex
^(?:Sim|Não|Parcial|Não Aplicável)$
```

Regex aqui valida o formato; ela não decide qual valor é correto.

### Motor híbrido de decisão

Para cada critério:

```text
1. Recuperar evidências favoráveis.
2. Recuperar evidências contrárias.
3. Ler o contexto completo dos trechos.
4. Aplicar a definição oficial do critério.
5. Escolher somente um valor permitido.
6. Registrar justificativa e evidência.
7. Executar regras de coerência.
8. Calcular a nota de forma determinística.
```

### Validações semânticas de coerência

Exemplos inspirados no Prompt 1:

- Se o cliente permaneceu reclamando no encerramento, o humor final não deve ser classificado como positivo sem evidência adicional.
- Se o cliente repetiu a mesma necessidade, verificar os critérios de compreensão e esforço.
- Se não houve próximos passos, o critério correspondente não pode ser positivo.
- Se ocorreu linguagem ofensiva, a avaliação comportamental deve refletir o fato.
- Se houve desligamento inadequado, revisar resolutividade e inaderência.
- Se o cliente elogiou espontaneamente, verificar a bonificação sem substituir a avaliação dos demais critérios.

Essas são regras de consistência, não atalhos absolutos. A evidência e as exceções previstas na matriz continuam obrigatórias.

### Estrutura sugerida

```text
avaliar-monitoria-atendimento/
├── SKILL.md
├── references/
│   ├── matriz-de-criterios.md
│   ├── regras-de-coerencia.md
│   ├── score-experiencia.md
│   ├── riscos-e-impactos.md
│   └── causa-raiz.md
└── scripts/
    ├── calcular_scores.py
    └── validar_resultado.py
```

## Skill 4 — `gerar-relatorio-monitoria`

### Objetivo

Converter o resultado estruturado em uma apresentação gerencial de 14 blocos, sem recalcular ou reinterpretar a monitoria.

### Entrada

- Resultado técnico validado da Skill 3.

### Saída

- Relatório visual completo.
- Cabeçalho com dados pessoais mascarados.
- Tabelas de critérios.
- Feedback, coaching e plano de ação vinculados às evidências.
- Conclusão executiva.

### Aplicação de NLP

- Produzir resumo executivo objetivo.
- Evitar duplicações literais entre blocos.
- Converter achados técnicos em linguagem gerencial.
- Relacionar recomendações às falhas observadas.
- Manter tom claro, profissional e não acusatório.

### Aplicação semântica

- Verificar se a conclusão representa os resultados técnicos.
- Confirmar que a recomendação responde à causa identificada.
- Impedir que falha sistêmica seja atribuída ao operador.
- Evitar contradição entre feedback, score, causa raiz e conclusão.
- Diferenciar score do operador de score da experiência.

### Aplicação de regex e validações estruturais

Regex pode verificar:

- presença dos 14 títulos obrigatórios;
- padrão de nota, como `85/100`;
- ausência de CPF não mascarado;
- ausência de blocos JSON quando não solicitados;
- códigos de critérios esperados;
- campos vazios ou marcadores não substituídos.

Exemplos:

```regex
# Nota no intervalo textual esperado — a faixa matemática ainda deve ser validada por código
\b(?:100|[1-9]?\d)/100\b

# Marcadores de template que não deveriam chegar ao relatório
<[^>]+>|\{\{[^}]+\}\}

# CPF formatado não mascarado
\b\d{3}\.\d{3}\.\d{3}-\d{2}\b
```

### Estrutura sugerida

```text
gerar-relatorio-monitoria/
├── SKILL.md
├── references/
│   ├── layout-14-blocos.md
│   └── padrao-de-escrita.md
├── assets/
│   └── modelo-relatorio.md
└── scripts/
    └── validar_relatorio.py
```

## Skill 5 — `orquestrar-monitoria-bancaria`

### Objetivo

Executar o fluxo completo e garantir que cada skill receba a entrada correta.

### Responsabilidades

- Criar o identificador do lote.
- Preservar os arquivos originais.
- Acionar as quatro skills na ordem correta.
- Interromper o fluxo quando uma entrada estiver inválida.
- Não consolidar avaliações reprovadas na validação.
- Manter os artefatos intermediários.
- Produzir um registro de execução.
- Encaminhar ao usuário exceções que exijam decisão humana.

### O que não deve fazer

- Não interpretar novamente a transcrição.
- Não alterar notas calculadas.
- Não substituir evidências.
- Não corrigir silenciosamente contradições.

### Estrutura sugerida

```text
orquestrar-monitoria-bancaria/
├── SKILL.md
└── references/
    └── contrato-entre-skills.md
```

## Contrato de dados entre as skills

Para que várias skills funcionem juntas, cada saída precisa ter um contrato estável.

Exemplo simplificado:

```json
{
  "lote_id": "2026-08",
  "arquivo_id": "atendimento-001",
  "entrada": {
    "status": "valida",
    "participantes_identificados": true,
    "dados_mascarados": true
  },
  "evidencias": [],
  "avaliacao": {
    "criterios": [],
    "score_operador": 0,
    "score_experiencia": 0
  },
  "validacao": {
    "status": "aprovada",
    "erros": [],
    "alertas": []
  }
}
```

## O que não fazer com regex

Não usar uma lista simples de palavras para tomar decisões como:

- `desculpa` significa empatia;
- `entendo` significa acolhimento;
- `prazo` significa que o prazo foi explicado;
- `obrigado` significa humor positivo;
- `resolver` significa atendimento resolutivo;
- ausência de uma palavra significa ausência do comportamento.

Exemplo de erro:

```text
Atendente: Entendo.
Cliente: Você não entendeu, porque está respondendo outra coisa.
```

A palavra `entendo` aparece, mas o contexto pode mostrar falha de compreensão. Regex localiza o termo; a semântica avalia o contexto; a regra oficial determina a classificação.

## O que não fazer com sentimento automático

Um classificador simples de sentimento não deve definir sozinho o humor do cliente.

Exemplo:

```text
Cliente: Ótimo, então vou precisar ligar pela quarta vez.
```

A palavra `ótimo` é positiva de forma isolada, mas o enunciado provavelmente expressa ironia e frustração. É necessário analisar contexto, histórico e encerramento.

## Regra de segurança analítica

Nenhuma punição, inaderência, risco ou redução de nota deve surgir apenas de:

- uma regex;
- uma palavra-chave;
- um score de sentimento;
- uma similaridade semântica isolada;
- uma inferência sem trecho rastreável.

Toda decisão deve combinar:

```text
regra oficial
+ evidência rastreável
+ contexto semântico
+ validação de coerência
+ cálculo determinístico
```

## Alternativa mais simples para a primeira versão

Embora o desenho completo possua cinco skills, a primeira implementação pode usar apenas uma skill com quatro módulos internos:

```text
monitorar-atendimento-bancario/
├── SKILL.md
├── references/
│   ├── preparacao.md
│   ├── evidencias.md
│   ├── criterios-e-scores.md
│   └── relatorio.md
└── scripts/
    ├── preparar_transcricao.py
    ├── calcular_scores.py
    └── validar_resultado.py
```

Essa alternativa deve ser escolhida se todas as etapas sempre forem executadas juntas.

## Decisão recomendada para o projeto

### Arquitetura lógica

Documentar desde já as cinco responsabilidades separadamente.

### Primeira implantação

Criar uma skill principal com quatro módulos internos e scripts determinísticos.

### Evolução

Separar fisicamente em cinco skills quando:

- a preparação for utilizada por outros processos;
- a extração de evidências precisar ser revisada separadamente;
- o cálculo possuir versionamento próprio;
- o relatório for gerado por outra equipe;
- houver necessidade comprovada de executar etapas de forma independente.

Portanto:

```text
O Prompt 1 contém 5 responsabilidades de skill.
Para começar, implemente 1 skill modular.
Quando houver independência operacional, evolua para 5 skills.
```

## Próximos passos sugeridos

1. Extrair do Prompt 1 a matriz única de campos, valores, pesos e penalidades.
2. Remover duplicações e identificar regras contraditórias.
3. Definir o esquema estruturado de saída.
4. Reunir exemplos anonimizados de transcrições.
5. Criar testes para regex de mascaramento.
6. Criar casos de teste semânticos positivos, negativos e ambíguos.
7. Implementar primeiro o cálculo e as validações determinísticas.
8. Só então empacotar a primeira skill funcional.

## Observação importante

Este aprendizado apresenta a arquitetura. Ele ainda não cria nem instala as skills funcionais. A implementação deve começar depois da consolidação das regras do Prompt 1, porque o arquivo contém seções repetidas e regras de apresentação que podem prevalecer sobre partes anteriores.

