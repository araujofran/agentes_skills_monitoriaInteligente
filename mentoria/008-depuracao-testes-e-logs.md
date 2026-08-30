# Aprendizado 008 — Depuração, testes e logs

Data: 30/08/2026

## Ferramentas instaladas

- `debugpy 1.8.21`: depuração remota e por breakpoints;
- `pytest 9.1.1`: execução dos testes;
- `pytest-cov`: cobertura;
- `pydantic 2.13.5`: validação de dados;
- `structlog 26.1.0`: logs estruturados;
- `rich`: saída legível no terminal;
- `ruff 0.16.5`: análise de qualidade e correções mecânicas.

As dependências estão declaradas em `requirements-dev.txt`.

## Logs

Os logs são gravados em:

```text
logs/quality-intelligence.log
```

O arquivo usa rotação de 5 MB e mantém até cinco versões anteriores. Os eventos registram inicialização, recebimento de arquivos e início, sucesso ou falha da análise semântica. Transcrições e chaves não são gravadas nos logs.

## Comandos

```powershell
# Testes
& '.\.venv\Scripts\python.exe' -m pytest -q

# Testes com cobertura
& '.\.venv\Scripts\python.exe' -m pytest --cov=audit_database --cov=semantic_engine

# Qualidade
& '.\.venv\Scripts\ruff.exe' check .

# Depurador aguardando conexão na porta 5678
& '.\.venv\Scripts\python.exe' -m debugpy --listen 5678 --wait-for-client -m streamlit run '.\app_auditoria_daycoval.py' --server.port 8765
```

## Resultado da validação

```text
9 testes aprovados
Cobertura dos módulos novos: 75%
Ruff: aprovado nos módulos novos
Sintaxe Python: aprovada
Arquivo de log: criado
```

