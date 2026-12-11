"""Testes unitários para o motor de triagem determinístico."""

from app.seed import INITIAL_RULES
from app.triage import evaluate_ticket


def _active_rules():
    return [{**r, "active": 1} for r in INITIAL_RULES]


def test_triage_matches_accent_and_case_insensitive():
    result = evaluate_ticket(
        title="VPN NÃO conecta",
        description="Usuário sem internet corporativa.",
        reported_impact="Médio",
        rules=_active_rules(),
    )
    assert result.category == "Rede"
    assert result.queue == "Infraestrutura"
    assert result.priority == "Alta"  # 35 (Rede/VPN) + 5 (Médio) = 40 -> Alta
    assert "Rede / VPN" in result.matched_rules


def test_triage_accumulates_multiple_rules_to_critical():
    result = evaluate_ticket(
        title="Servidor fora do ar",
        description="Sistema caiu e link caiu no datacenter.",
        reported_impact="Alto",
        rules=_active_rules(),
    )
    assert result.priority == "Crítica"
    assert result.score >= 70


def test_triage_ignores_inactive_rules():
    rules = [{**INITIAL_RULES[0], "active": 0}]
    result = evaluate_ticket(
        title="Sistema fora do ar",
        description="Tudo parado.",
        reported_impact="Alto",
        rules=rules,
    )
    assert result.category == "Geral"
    assert result.queue == "Triagem Humana"
    assert result.priority == "Média"


def test_triage_fallback_when_no_rule_matches():
    result = evaluate_ticket(
        title="Dúvida administrativa",
        description="Gostaria de saber o horário de funcionamento do refeitório.",
        reported_impact="Baixo",
        rules=_active_rules(),
    )
    assert result.category == "Geral"
    assert result.priority == "Média"
    assert result.queue == "Triagem Humana"
    assert result.score == 0
    assert "fallback" in result.reason.lower()
