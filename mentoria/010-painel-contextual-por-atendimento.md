# Aprendizado 010 — Painel contextual por atendimento

## Problema eliminado

O protótipo `dayri_storytelling_cx_poc.html` possui nomes, scores, narrativa e causa
raiz escritos diretamente no HTML. Ele é útil como referência visual, mas não pode
ser utilizado como relatório real porque mostraria a mesma história para todos os
clientes.

## Solução implementada

Cada análise concluída no SQLite ganhou a ação **Abrir painel dinâmico deste
atendimento**. O painel é reconstruído usando somente:

- `analyses.result_json` da análise selecionada;
- metadados da própria análise, como motor, modelo e data;
- transcrição relacionada pelo `transcript_id`;
- hash do arquivo para demonstrar sua proveniência.

O painel contextual apresenta scores, esforço, responsabilidade, storytelling,
diagnóstico, linha do tempo, insights, evidências e pareceres especializados quando
esses dados realmente estiverem persistidos.

## Regra contra conteúdo falso

Nenhum nome, score, causa raiz ou evento do HTML de demonstração é reaproveitado.
Quando uma análise antiga não possui determinado campo, a interface informa que o
dado não está disponível. Ela não tenta completar a lacuna com um caso pedagógico.

## Rastreabilidade

A seção **Proveniência do painel** informa o ID da análise, ID da transcrição,
arquivo, hash, motor, modelo e data de criação. Assim é possível comprovar exatamente
qual registro originou a visualização.

## Regra de publicação inteligente

Para uploads reais, Regex e NLP funcionam como sensores e seus resultados são enviados
como contexto estruturado para a LLM. A LLM deve adjudicar todos os critérios com
justificativa contextual. Enquanto essa etapa não for concluída, o relatório e o
painel ficam bloqueados; a aplicação não publica mais placeholders como se fossem
resultado de auditoria.
