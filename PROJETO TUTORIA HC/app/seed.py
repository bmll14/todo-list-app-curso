"""Seed inicial de regras de triagem e chamados de exemplo."""

from datetime import datetime, timezone

from app.database import get_connection
from app.triage import evaluate_ticket

INITIAL_RULES = [
    {
        "name": "Indisponibilidade / Urgência Crítica",
        "keywords": "fora do ar,sistema caiu,parado,indisponivel,urgente",
        "category": "Sistemas",
        "queue": "Sustentação",
        "weight": 50,
    },
    {
        "name": "Acesso Bloqueado / Senha",
        "keywords": "senha,bloqueado,login,acesso negado,mfa,token",
        "category": "Acessos",
        "queue": "IAM / Acessos",
        "weight": 30,
    },
    {
        "name": "Novo Acesso / Permissão",
        "keywords": "criar usuario,novo acesso,permissao,liberar pasta",
        "category": "Acessos",
        "queue": "IAM / Acessos",
        "weight": 15,
    },
    {
        "name": "Rede / VPN",
        "keywords": "vpn,wifi,sem internet,rede lenta,cabo de rede",
        "category": "Rede",
        "queue": "Infraestrutura",
        "weight": 35,
    },
    {
        "name": "Servidor / Queda de Link",
        "keywords": "servidor,switch,link caiu,datacenter",
        "category": "Rede",
        "queue": "Infraestrutura",
        "weight": 55,
    },
    {
        "name": "Erro em Sistema / Bug",
        "keywords": "erro 500,bug,travando,erp,crm,sistema",
        "category": "Sistemas",
        "queue": "Sustentação",
        "weight": 25,
    },
    {
        "name": "Hardware Crítico",
        "keywords": "nao liga,tela azul,queimou,notebook morreu",
        "category": "Hardware",
        "queue": "Suporte Local",
        "weight": 40,
    },
    {
        "name": "Periféricos / Solicitação",
        "keywords": "mouse,teclado,monitor,impressora,headset",
        "category": "Hardware",
        "queue": "Suporte Local",
        "weight": 10,
    },
]

INITIAL_TICKETS = [
    {
        "requester_name": "Mariana Silva",
        "department": "Financeiro",
        "title": "ERP fora do ar para toda a equipe",
        "description": "Sistema caiu após a atualização da manhã e estamos parados sem conseguir emitir notas.",
        "reported_impact": "Alto",
        "status": "Aberto",
    },
    {
        "requester_name": "Carlos Mendes",
        "department": "Comercial",
        "title": "VPN não conecta em home office",
        "description": "Estou sem internet corporativa pela VPN desde cedo, preciso acessar o CRM.",
        "reported_impact": "Alto",
        "status": "Em Atendimento",
    },
    {
        "requester_name": "Fernanda Costa",
        "department": "RH",
        "title": "Usuário bloqueado no login",
        "description": "Errei a senha 3 vezes e agora aparece acesso negado com token MFA.",
        "reported_impact": "Médio",
        "status": "Aberto",
    },
    {
        "requester_name": "Rafael Oliveira",
        "department": "Operações",
        "title": "Troca de mouse com clique duplo",
        "description": "O mouse da estação 14 está falhando o botão esquerdo.",
        "reported_impact": "Baixo",
        "status": "Resolvido",
    },
    {
        "requester_name": "Juliana Alves",
        "department": "Diretoria",
        "title": "Dúvida sobre fluxo de aprovação",
        "description": "Gostaria de entender qual área devo acionar para revisar um documento interno.",
        "reported_impact": "Médio",
        "status": "Aberto",
    },
]


def seed_if_empty() -> None:
    """Popula regras e chamados iniciais se o banco estiver vazio."""
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        rules_count = conn.execute("SELECT COUNT(*) FROM triage_rules").fetchone()[0]
        if rules_count == 0:
            conn.executemany(
                """
                INSERT INTO triage_rules (name, keywords, category, queue, weight, active, created_at)
                VALUES (?, ?, ?, ?, ?, 1, ?)
                """,
                [
                    (r["name"], r["keywords"], r["category"], r["queue"], r["weight"], now)
                    for r in INITIAL_RULES
                ],
            )

        tickets_count = conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
        if tickets_count == 0:
            active_rules = [
                dict(row)
                for row in conn.execute("SELECT * FROM triage_rules WHERE active = 1").fetchall()
            ]
            for item in INITIAL_TICKETS:
                result = evaluate_ticket(
                    title=item["title"],
                    description=item["description"],
                    reported_impact=item["reported_impact"],
                    rules=active_rules,
                )
                conn.execute(
                    """
                    INSERT INTO tickets (
                        requester_name, department, title, description, reported_impact,
                        category, priority, queue, status, triage_reason, triage_score,
                        is_manual_override, manual_note, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, NULL, ?, ?)
                    """,
                    (
                        item["requester_name"],
                        item["department"],
                        item["title"],
                        item["description"],
                        item["reported_impact"],
                        result.category,
                        result.priority,
                        result.queue,
                        item["status"],
                        result.reason,
                        result.score,
                        now,
                        now,
                    ),
                )
