"""Schemas Pydantic para entrada e saída da API FastAPI."""

from typing import Literal, Optional
from pydantic import BaseModel, Field

ImpactLevel = Literal["Baixo", "Médio", "Alto"]
PriorityLevel = Literal["Baixa", "Média", "Alta", "Crítica"]
TicketStatus = Literal["Aberto", "Em Atendimento", "Resolvido"]


class TicketCreate(BaseModel):
    requester_name: str = Field(..., min_length=2, max_length=100)
    department: str = Field(..., min_length=2, max_length=100)
    title: str = Field(..., min_length=3, max_length=150)
    description: str = Field(..., min_length=5, max_length=2000)
    reported_impact: ImpactLevel = "Médio"


class TicketUpdate(BaseModel):
    category: Optional[str] = Field(default=None, min_length=2, max_length=60)
    priority: Optional[PriorityLevel] = None
    queue: Optional[str] = Field(default=None, min_length=2, max_length=80)
    status: Optional[TicketStatus] = None
    manual_note: Optional[str] = Field(default=None, max_length=500)


class TicketOut(BaseModel):
    id: int
    requester_name: str
    department: str
    title: str
    description: str
    reported_impact: str
    category: str
    priority: str
    queue: str
    status: str
    triage_reason: str
    triage_score: int
    is_manual_override: bool
    manual_note: Optional[str]
    created_at: str
    updated_at: str


class RuleCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    keywords: str = Field(..., min_length=2, max_length=500)
    category: str = Field(..., min_length=2, max_length=60)
    queue: str = Field(..., min_length=2, max_length=80)
    weight: int = Field(default=20, ge=1, le=100)
    active: bool = True


class RuleUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    keywords: Optional[str] = Field(default=None, min_length=2, max_length=500)
    category: Optional[str] = Field(default=None, min_length=2, max_length=60)
    queue: Optional[str] = Field(default=None, min_length=2, max_length=80)
    weight: Optional[int] = Field(default=None, ge=1, le=100)
    active: Optional[bool] = None


class RuleOut(BaseModel):
    id: int
    name: str
    keywords: str
    category: str
    queue: str
    weight: int
    active: bool
    created_at: str


class TriageSimulateIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    description: str = Field(default="", max_length=2000)
    reported_impact: ImpactLevel = "Médio"


class TriageSimulateOut(BaseModel):
    category: str
    priority: str
    queue: str
    score: int
    reason: str
    matched_rules: list[str]
