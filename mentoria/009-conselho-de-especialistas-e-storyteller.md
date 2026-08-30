# Aprendizado 009 — Conselho de Especialistas e Storyteller

## Decisão arquitetural

O Prompt 1 permanece como a única fonte de verdade para códigos, pesos, critérios,
inaderências, classificações, fórmulas e estrutura oficial dos 14 blocos. O novo
material foi incorporado como uma camada consultiva, sem poder para substituir ou
reescrever essas regras.

## Conselho de Especialistas

Uma única execução semântica passa a observar o atendimento por cinco perspectivas:

1. **Auditor de Qualidade:** relacionamento, conduta, resolutividade e CX conforme os
   critérios oficiais.
2. **Analista de CX:** jornada, esforço, fricção, humor e chance de recontato.
3. **Especialista em Causa Raiz:** motivo aparente, causa identificada, causa raiz,
   dono da jornada e responsabilidade.
4. **Monitor de Risco e Compliance:** reclamação, cancelamento, ouvidoria, risco
   regulatório, fraude e LGPD, somente quando houver evidência.
5. **Coach de Treinamento:** pontos fortes e ações de desenvolvimento, sem culpar o
   operador por falhas de processo, plataforma ou política.

Cada parecer contém veredito, achados, evidências e ação recomendada. As perspectivas
são geradas juntas em uma saída JSON estrita para reduzir contradições e evitar que
cinco execuções independentes criem cinco versões conflitantes do mesmo atendimento.

## Storyteller

O Storyteller não inventa nem decide. Ele converte o resultado já analisado em uma
narrativa cronológica, acompanhada de linha do tempo, impacto gerencial e âncoras
textuais. Exemplos fornecidos como referência nunca podem ser usados como fatos da
transcrição real.

## Travas determinísticas

Após o retorno semântico, o código local verifica:

- cobertura completa dos 25 critérios e 7 inaderências;
- aplicação de nota zero quando existe inaderência crítica confirmada;
- coerência entre não resolução e probabilidade de recontato;
- separação e limites dos scores de Operador e Experiência;
- preenchimento de evidência para cada classificação.

Se alguma trava falhar, o relatório fica marcado para revisão humana. Todo o conselho,
a narrativa, a linha do tempo e a matriz de coerência são salvos junto com a análise
no SQLite e permanecem disponíveis no CRUD.

## Fluxo resultante

`Upload → mascaramento → Regex/NLP → Prompt 1 → conselho semântico → cálculo local →`
`travas de coerência → storyteller → SQLite/CRUD → revisão humana/publicação`
