"""Aplicação FastAPI para a POC de Triagem de Chamados de Suporte."""

from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.database import get_connection, init_db
from app.schemas import (
    RuleCreate,
    RuleOut,
    RuleUpdate,
    TicketCreate,
    TicketOut,
    TicketUpdate,
    TriageSimulateIn,
    TriageSimulateOut,
)
from app.seed import seed_if_empty
from app.triage import evaluate_ticket

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Inicializa o banco SQLite e popula dados iniciais na subida da API."""
    init_db()
    seed_if_empty()
    yield


app = FastAPI(
    title="POC Triagem de Chamados",
    version="0.1.0",
    lifespan=lifespan,
)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


def _row_to_ticket(row) -> TicketOut:
    data = dict(row)
    data["is_manual_override"] = bool(data["is_manual_override"])
    return TicketOut(**data)


def _row_to_rule(row) -> RuleOut:
    data = dict(row)
    data["active"] = bool(data["active"])
    return RuleOut(**data)


@app.get("/", include_in_schema=False)
def serve_index():
    """Entrega a interface web principal."""
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Front-end não encontrado.")
    return FileResponse(str(index_path))


@app.get("/api/stats")
def get_stats():
    """Retorna contadores resumidos para os cards do painel."""
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
        by_status = {
            row["status"]: row["cnt"]
            for row in conn.execute(
                "SELECT status, COUNT(*) AS cnt FROM tickets GROUP BY status"
            ).fetchall()
        }
        by_priority = {
            row["priority"]: row["cnt"]
            for row in conn.execute(
                "SELECT priority, COUNT(*) AS cnt FROM tickets GROUP BY priority"
            ).fetchall()
        }
    return {
        "total": total,
        "abertos": by_status.get("Aberto", 0),
        "em_atendimento": by_status.get("Em Atendimento", 0),
        "resolvidos": by_status.get("Resolvido", 0),
        "criticos_altos": by_priority.get("Crítica", 0) + by_priority.get("Alta", 0),
        "by_status": by_status,
        "by_priority": by_priority,
    }


@app.get("/api/tickets", response_model=list[TicketOut])
def list_tickets(
    status: Optional[str] = Query(default=None),
    priority: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    queue: Optional[str] = Query(default=None),
    q: Optional[str] = Query(default=None),
):
    """Lista chamados com filtros opcionais e ordenação por criticidade."""
    clauses: list[str] = []
    params: list[str] = []

    if status:
        clauses.append("status = ?")
        params.append(status)
    if priority:
        clauses.append("priority = ?")
        params.append(priority)
    if category:
        clauses.append("category = ?")
        params.append(category)
    if queue:
        clauses.append("queue = ?")
        params.append(queue)
    if q:
        clauses.append("(title LIKE ? OR description LIKE ? OR requester_name LIKE ?)")
        like = f"%{q}%"
        params.extend([like, like, like])

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    order_sql = """
        ORDER BY
            CASE priority
                WHEN 'Crítica' THEN 1
                WHEN 'Alta' THEN 2
                WHEN 'Média' THEN 3
                ELSE 4
            END,
            id DESC
    """
    with get_connection() as conn:
        rows = conn.execute(f"SELECT * FROM tickets {where_sql} {order_sql}", params).fetchall()
    return [_row_to_ticket(row) for row in rows]


@app.post("/api/tickets", response_model=TicketOut, status_code=201)
def create_ticket(payload: TicketCreate):
    """Cria um novo chamado e executa a triagem automática."""
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        active_rules = [
            dict(row)
            for row in conn.execute("SELECT * FROM triage_rules WHERE active = 1").fetchall()
        ]
        result = evaluate_ticket(
            title=payload.title,
            description=payload.description,
            reported_impact=payload.reported_impact,
            rules=active_rules,
        )
        cursor = conn.execute(
            """
            INSERT INTO tickets (
                requester_name, department, title, description, reported_impact,
                category, priority, queue, status, triage_reason, triage_score,
                is_manual_override, manual_note, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Aberto', ?, ?, 0, NULL, ?, ?)
            """,
            (
                payload.requester_name.strip(),
                payload.department.strip(),
                payload.title.strip(),
                payload.description.strip(),
                payload.reported_impact,
                result.category,
                result.priority,
                result.queue,
                result.reason,
                result.score,
                now,
                now,
            ),
        )
        created = conn.execute(
            "SELECT * FROM tickets WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return _row_to_ticket(created)


@app.patch("/api/tickets/{ticket_id}", response_model=TicketOut)
def update_ticket(ticket_id: int, payload: TicketUpdate):
    """Permite reclassificação manual ou alteração de status de um chamado."""
    with get_connection() as conn:
        existing = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Chamado não encontrado.")

        new_category = payload.category.strip() if payload.category else existing["category"]
        new_priority = payload.priority or existing["priority"]
        new_queue = payload.queue.strip() if payload.queue else existing["queue"]
        new_status = payload.status or existing["status"]
        new_note = payload.manual_note if payload.manual_note is not None else existing["manual_note"]

        triage_changed = (
            new_category != existing["category"]
            or new_priority != existing["priority"]
            or new_queue != existing["queue"]
        )
        is_override = 1 if (existing["is_manual_override"] or triage_changed) else 0
        now = datetime.now(timezone.utc).isoformat()

        conn.execute(
            """
            UPDATE tickets
            SET category = ?, priority = ?, queue = ?, status = ?,
                is_manual_override = ?, manual_note = ?, updated_at = ?
            WHERE id = ?
            """,
            (new_category, new_priority, new_queue, new_status, is_override, new_note, now, ticket_id),
        )
        updated = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return _row_to_ticket(updated)


@app.get("/api/rules", response_model=list[RuleOut])
def list_rules():
    """Lista todas as regras de triagem cadastradas."""
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM triage_rules ORDER BY weight DESC, id ASC").fetchall()
    return [_row_to_rule(row) for row in rows]


@app.post("/api/rules", response_model=RuleOut, status_code=201)
def create_rule(payload: RuleCreate):
    """Cria uma nova regra de triagem."""
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO triage_rules (name, keywords, category, queue, weight, active, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.name.strip(),
                payload.keywords.strip(),
                payload.category.strip(),
                payload.queue.strip(),
                payload.weight,
                1 if payload.active else 0,
                now,
            ),
        )
        created = conn.execute(
            "SELECT * FROM triage_rules WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return _row_to_rule(created)


@app.patch("/api/rules/{rule_id}", response_model=RuleOut)
def update_rule(rule_id: int, payload: RuleUpdate):
    """Atualiza campos ou ativa/desativa uma regra existente."""
    with get_connection() as conn:
        existing = conn.execute("SELECT * FROM triage_rules WHERE id = ?", (rule_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Regra não encontrada.")

        name = payload.name.strip() if payload.name is not None else existing["name"]
        keywords = payload.keywords.strip() if payload.keywords is not None else existing["keywords"]
        category = payload.category.strip() if payload.category is not None else existing["category"]
        queue = payload.queue.strip() if payload.queue is not None else existing["queue"]
        weight = payload.weight if payload.weight is not None else existing["weight"]
        active = (1 if payload.active else 0) if payload.active is not None else existing["active"]

        conn.execute(
            """
            UPDATE triage_rules
            SET name = ?, keywords = ?, category = ?, queue = ?, weight = ?, active = ?
            WHERE id = ?
            """,
            (name, keywords, category, queue, weight, active, rule_id),
        )
        updated = conn.execute("SELECT * FROM triage_rules WHERE id = ?", (rule_id,)).fetchone()
    return _row_to_rule(updated)


@app.delete("/api/rules/{rule_id}", status_code=204)
def delete_rule(rule_id: int):
    """Remove uma regra de triagem pelo ID."""
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM triage_rules WHERE id = ?", (rule_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Regra não encontrada.")


@app.post("/api/triage/simulate", response_model=TriageSimulateOut)
def simulate_triage(payload: TriageSimulateIn):
    """Simula a classificação de um texto contra as regras ativas sem salvar chamado."""
    with get_connection() as conn:
        active_rules = [
            dict(row)
            for row in conn.execute("SELECT * FROM triage_rules WHERE active = 1").fetchall()
        ]
    result = evaluate_ticket(
        title=payload.title,
        description=payload.description,
        reported_impact=payload.reported_impact,
        rules=active_rules,
    )
    return TriageSimulateOut(
        category=result.category,
        priority=result.priority,
        queue=result.queue,
        score=result.score,
        reason=result.reason,
        matched_rules=result.matched_rules,
    )
