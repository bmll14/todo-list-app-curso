"""Motor determinístico de triagem de chamados baseado em regras e pontuação."""

from dataclasses import dataclass
import unicodedata
from typing import Any, Mapping, Sequence

IMPACT_BONUS: dict[str, int] = {
    "Alto": 20,
    "Médio": 5,
    "Baixo": 0,
}

FALLBACK_CATEGORY = "Geral"
FALLBACK_PRIORITY = "Média"
FALLBACK_QUEUE = "Triagem Humana"


@dataclass(frozen=True)
class TriageResult:
    """Resultado estruturado da avaliação automática de um chamado."""

    category: str
    priority: str
    queue: str
    score: int
    reason: str
    matched_rules: list[str]


def normalize_text(text: str) -> str:
    """Converte para minúsculas e remove acentos para comparação consistente."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def score_to_priority(score: int) -> str:
    """Mapeia a pontuação acumulada para o nível de prioridade."""
    if score >= 70:
        return "Crítica"
    if score >= 40:
        return "Alta"
    if score >= 20:
        return "Média"
    return "Baixa"


def evaluate_ticket(
    title: str,
    description: str,
    reported_impact: str,
    rules: Sequence[Mapping[str, Any]],
) -> TriageResult:
    """Avalia título e descrição contra as regras ativas e retorna a classificação."""
    normalized_content = normalize_text(f"{title} {description}")
    category_scores: dict[tuple[str, str], int] = {}
    matched_details: list[str] = []
    matched_rule_names: list[str] = []
    total_score = 0

    for rule in rules:
        if not rule.get("active", 1):
            continue

        raw_keywords = str(rule.get("keywords", ""))
        keywords = [normalize_text(k.strip()) for k in raw_keywords.split(",") if k.strip()]
        hits = [kw for kw in keywords if kw in normalized_content]
        if not hits:
            continue

        weight = int(rule.get("weight", 0))
        category = str(rule["category"])
        queue = str(rule["queue"])
        rule_name = str(rule["name"])

        total_score += weight
        key = (category, queue)
        category_scores[key] = category_scores.get(key, 0) + weight
        matched_rule_names.append(rule_name)
        matched_details.append(f'Regra "{rule_name}" (+{weight}: {", ".join(hits)})')

    if not category_scores:
        return TriageResult(
            category=FALLBACK_CATEGORY,
            priority=FALLBACK_PRIORITY,
            queue=FALLBACK_QUEUE,
            score=0,
            reason="Nenhuma regra automática correspondeu ao texto; encaminhado para Triagem Humana (fallback).",
            matched_rules=[],
        )

    impact_bonus = IMPACT_BONUS.get(reported_impact, 0)
    total_score += impact_bonus
    if impact_bonus > 0:
        matched_details.append(f"Impacto {reported_impact} (+{impact_bonus})")

    winning_category, winning_queue = max(category_scores.items(), key=lambda item: item[1])[0]
    priority = score_to_priority(total_score)
    reason = f"{'; '.join(matched_details)} → Score {total_score} ({priority})."

    return TriageResult(
        category=winning_category,
        priority=priority,
        queue=winning_queue,
        score=total_score,
        reason=reason,
        matched_rules=matched_rule_names,
    )
