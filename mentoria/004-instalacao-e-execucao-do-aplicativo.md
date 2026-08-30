# Aprendizado 004 — Instalação e execução do aplicativo

Data: 30/08/2026

## Ambiente criado

As dependências foram instaladas em um ambiente virtual isolado dentro do projeto:

```text
.venv/
```

Isso evita alterar a instalação global do Python e reduz conflitos com outros projetos.

## Dependências instaladas

As dependências principais declaradas em `requirements.txt` são:

```text
streamlit
pandas
```

O Streamlit instalou automaticamente suas dependências auxiliares.

## Comando para executar

No PowerShell, dentro da pasta do projeto:

```powershell
& '.\.venv\Scripts\python.exe' -m streamlit run '.\app_auditoria_daycoval.py'
```

Para usar a mesma porta validada:

```powershell
& '.\.venv\Scripts\python.exe' -m streamlit run '.\app_auditoria_daycoval.py' --server.port 8765
```

Depois, acessar:

```text
http://localhost:8765
```

## Validação realizada

- Sintaxe Python aprovada.
- Cinco testes automatizados aprovados.
- Servidor Streamlit iniciado.
- Página local respondeu com HTTP 200.

## Observação

A primeira tentativa de instalação global foi recusada pelo Windows por falta de permissão na pasta de usuário. A instalação foi então feita corretamente no `.venv` do próprio projeto.

