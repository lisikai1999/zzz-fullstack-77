from __future__ import annotations
from pydantic import BaseModel


class RuleCreate(BaseModel):
    lhs: str
    rhs: list[str]
    is_terminal: bool


class GrammarCreate(BaseModel):
    name: str
    description: str = ""
    start_symbol: str = "S"
    rules: list[RuleCreate] = []


class GrammarUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    start_symbol: str | None = None
    rules: list[RuleCreate] | None = None


class RuleResponse(BaseModel):
    id: int
    lhs: str
    rhs: list[str]
    is_terminal: bool

    class Config:
        from_attributes = True


class GrammarResponse(BaseModel):
    id: int
    name: str
    description: str
    start_symbol: str
    rules: list[RuleResponse] = []

    class Config:
        from_attributes = True


class GrammarListItem(BaseModel):
    id: int
    name: str
    description: str
    start_symbol: str

    class Config:
        from_attributes = True


# --- CFG Parse ---
class CFGParseRequest(BaseModel):
    grammar_id: int
    sentence: str
    tokens: list[str] | None = None


class CYKStepResponse(BaseModel):
    row: int
    col: int
    symbol: str
    rule: str
    split: int | None = None


class CYKParseResponse(BaseModel):
    success: bool
    matrix: list[list[list[str]]]
    steps: list[CYKStepResponse]
    parse_trees: list[dict]
    failure_position: int | None
    tokens: list[str]


# --- Dependency Parse ---
class ArcInput(BaseModel):
    head: int
    dep: int
    relation: str


class DepParseRequest(BaseModel):
    tokens: list[str]
    gold_arcs: list[ArcInput]


class TransitionStateResponse(BaseModel):
    step: int
    action: str
    relation: str | None
    stack: list[int]
    buffer: list[int]
    arcs: list[dict]
    is_valid: bool
    violation: str | None


class DepParseResponse(BaseModel):
    sentence: list[str]
    steps: list[TransitionStateResponse]
    final_arcs: list[dict]
    is_projective: bool
    crossing_arcs: list[dict]


class ValidateTransitionRequest(BaseModel):
    tokens: list[str]
    gold_arcs: list[ArcInput]
    current_state: dict
    action: str
    relation: str = "dep"


class ValidateTransitionResponse(BaseModel):
    is_valid: bool
    violation: str | None
    is_oracle_recommended: bool
    oracle_action: str
    oracle_relation: str


# --- Corpus ---
class CorpusCreate(BaseModel):
    name: str


class SentenceCreate(BaseModel):
    text: str
    tokens: list[str]


class CorpusResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class SentenceResponse(BaseModel):
    id: int
    text: str
    tokens: list[str]

    class Config:
        from_attributes = True
