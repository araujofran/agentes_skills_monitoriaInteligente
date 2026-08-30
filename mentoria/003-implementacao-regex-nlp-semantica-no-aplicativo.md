# Aprendizado 003 — Implementação de regex, NLP e semântica no aplicativo

Data: 30/08/2026

## Arquivo ajustado

O projeto não continha `script.py`. O único script Python encontrado foi `app_auditoria_daycoval.py`, que foi adotado como o aplicativo correto.

## Problema encontrado

Uploads reais recebiam uma resposta simulada fixa. Independentemente do conteúdo, o aplicativo atribuía nota 70, causa raiz, endereço desatualizado, produto, falhas e recomendações não extraídas da transcrição.

Isso contrariava a regra central do Prompt 1: não inventar fatos e exigir evidência para as conclusões.

## Solução implementada

O aplicativo agora possui:

- regex para protocolo, CPF, CEP, e-mail, valores, telefone, datas e horários;
- mascaramento de CPF, telefone e e-mail na cópia exibida;
- reconhecimento de variações de rótulos de cliente e atendente;
- numeração e rastreabilidade das evidências;
- normalização linguística sem alterar o texto usado como evidência;
- NLP heurístico para localizar repetição, esforço, prazos, próximos passos, desculpas, elogios e sinais explícitos de risco;
- mapa de evidências candidatas com participante, linha, trecho, método e confiança;
- matriz completa dos 25 critérios pontuáveis do Prompt 1;
- matriz das sete inaderências críticas;
- cálculo determinístico que só funciona com classificações oficiais completas;
- bloqueio de score e classificação quando a análise estiver incompleta;
- separação permanente entre Score Operador e Score Experiência;
- relatório de 14 blocos preservado;
- indicação clara de revisão necessária para conclusões semânticas;
- hash curto para rastrear o arquivo analisado sem usar dados pessoais.

## Regra aplicada

```text
Regex localiza padrões.
NLP propõe evidências.
Semântica exige contexto.
Regras oficiais classificam.
Código determinístico calcula.
```

## Comportamento seguro para uploads

Quando não existe interpretação semântica integral validada, o aplicativo retorna:

```text
Score Operador: Não calculado
Classificação: Revisão necessária
Score Experiência: Não calculado
```

Isso evita que palavras-chave ou ausência de palavras sejam convertidas automaticamente em falhas, inaderências ou punições.

## Testes criados

O arquivo `test_core_pipeline.py` valida:

1. mascaramento de CPF, telefone e e-mail;
2. reconhecimento de variações dos participantes;
3. extração de evidências candidatas com linha rastreável;
4. bloqueio de notas inventadas em uploads;
5. cálculo apenas com classificações oficiais completas.

Resultado da execução:

```text
5 testes executados
5 testes aprovados
```

## Dependências

Foi criado `requirements.txt` contendo:

```text
streamlit
pandas
```

O runtime de validação possuía Python, mas não possuía Streamlit. Por isso, foram validados a sintaxe e o núcleo funcional; a inicialização visual completa depende da instalação das dependências declaradas.

## Limite atual

O aplicativo implementa regex e NLP heurístico local. Ele ainda não possui um modelo semântico configurado para julgar integralmente os 25 critérios. Até essa integração existir, o sistema corretamente se abstém de gerar nota para uploads novos.

Os presets existentes continuam sendo exemplos pedagógicos previamente preenchidos e não devem ser confundidos com análise automática de novos arquivos.

