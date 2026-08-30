# Aprendizado 006 — Por que a análise fica pendente

Data: 30/08/2026

## Resposta direta

Regex e NLP heurístico estão sendo executados. Entretanto, o aplicativo ainda não possui um motor semântico completo conectado para julgar os 25 critérios do Prompt 1.

Por isso o sistema consegue mostrar:

- protocolo;
- CEP;
- quantidade de palavras;
- turnos do cliente;
- turnos do atendente;
- evidências candidatas;
- alguns sinais de repetição, esforço ou risco.

Mas não consegue concluir automaticamente, com segurança:

- empatia genuína;
- acolhimento;
- paciência;
- clareza;
- foco;
- sondagem adequada;
- resolutividade;
- expectativa atendida;
- causa raiz;
- responsabilidade;
- score final.

## O que cada camada faz atualmente

### Regex — implementada

Localiza padrões literais como protocolo, CPF, CEP, e-mail, telefone, datas, horários e valores.

### NLP heurístico — parcialmente implementado

Separa os participantes, conta os turnos e procura expressões relacionadas a repetição, esforço, prazos, próximos passos, desculpas, elogios e riscos explícitos.

### Semântica — ainda não implementada integralmente

O código possui uma tabela `SEMANTIC_CUES`, mas ela procura expressões indicativas. Isso não equivale a compreender toda a conversa, contradições, ironia, evolução do humor, causalidade ou desfecho.

Portanto, o rótulo `NLP & Semântica` deve ser entendido atualmente como `NLP heurístico e evidências semânticas candidatas`.

## Evidência de que as camadas iniciais funcionaram

Na transcrição examinada, o aplicativo apresentou:

```text
Protocolo: 260797716
CEP: 99116-583
Palavras: 1455
Turnos do cliente: 58
Turnos do atendente: 59
Evidências candidatas: 7
```

Isso comprova a execução de regex, segmentação e NLP heurístico.

## Por que a nota é bloqueada

O cálculo exige que todos os critérios possuam uma classificação oficial:

```text
Sim
Não
Parcial
Não Aplicável
```

Como os critérios estão com `Revisão necessária`, o cálculo retorna `Não calculado`. Essa proteção foi colocada para impedir a situação anterior, na qual todo upload recebia nota e conclusões fictícias.

## O que falta para uma análise completa

É necessário implementar uma etapa semântica que:

1. leia a transcrição inteira;
2. leia as regras relevantes do Prompt 1;
3. avalie cada critério separadamente;
4. apresente evidência favorável e contrária;
5. selecione somente valores permitidos;
6. indique insuficiência quando realmente não houver evidência;
7. execute as regras de coerência;
8. devolva resultado estruturado;
9. permita ao código calcular os scores;
10. gere os 14 blocos a partir do resultado validado.

Essa etapa pode ser feita por um modelo de linguagem configurado por API ou por revisão humana assistida. Regex sozinha e listas de palavras não são suficientes.

## Arquitetura final esperada

```text
Regex e mascaramento
        ↓
NLP e segmentação
        ↓
Mapa de evidências candidatas
        ↓
Motor semântico completo
        ↓
Validação dos 25 critérios e 7 inaderências
        ↓
Cálculo determinístico
        ↓
Relatório de 14 blocos
```

## Observação de consistência encontrada

No exemplo, o campo `Esforço do cliente` apresentou `Sinal encontrado`, mas a evidência exibida dizia que não havia evidência suficiente. Isso ocorre porque a verificação geral encontrou um sinal de esforço, mas a recuperação posterior exigiu que o sinal estivesse especificamente em uma fala classificada como cliente.

Essa inconsistência deve ser corrigida na próxima implementação para que resultado e evidência usem exatamente o mesmo filtro.

