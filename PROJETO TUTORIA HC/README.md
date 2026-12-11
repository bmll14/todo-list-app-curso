# POC — Sistema de Triagem de Chamados de Suporte

Prova de Conceito (POC) de um sistema de triagem automática de chamados para Helpdesk de TI interno, com **FastAPI**, **HTML + Tailwind CSS** e **SQLite**.

## Funcionalidades
- **Abrir Chamado:** Formulário com classificação automática imediata (Categoria, Prioridade, Fila responsável e Justificativa).
- **Fila de Triagem:** Painel com cards de resumo, filtros por texto/status/prioridade/categoria e modal para reclassificação manual.
- **Regras de Classificação:** Simulador de triagem em tempo real, listagem, criação e ativação/desativação de regras no SQLite.
- **Seed inicial:** Banco populado automaticamente com 8 regras e 5 chamados de exemplo na primeira execução.

## Requisitos
- Python 3.11+

## Como executar

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Acesse no navegador: `http://127.0.0.1:8000`

## Como rodar os testes

```powershell
pytest -v
```
