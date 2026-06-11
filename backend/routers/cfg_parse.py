import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Grammar as GrammarModel, CNFRule
from ..schemas import CFGParseRequest, CYKParseResponse, CYKStepResponse
from ..core.cfg.grammar import Grammar, Production
from ..core.cfg.cnf import convert_to_cnf
from ..core.cfg.cyk import cyk_parse
from ..config import MAX_PARSE_TREES

router = APIRouter(prefix="/api/cfg", tags=["cfg"])


@router.post("/parse", response_model=CYKParseResponse)
def parse_sentence(data: CFGParseRequest, db: Session = Depends(get_db)):
    grammar_model = db.query(GrammarModel).filter(GrammarModel.id == data.grammar_id).first()
    if not grammar_model:
        raise HTTPException(status_code=404, detail="语法不存在")

    tokens = data.tokens if data.tokens else data.sentence.split()
    if not tokens:
        raise HTTPException(status_code=400, detail="句子不能为空")

    cnf_grammar = _get_cnf_grammar(grammar_model, db)
    result = cyk_parse(cnf_grammar, tokens, max_trees=MAX_PARSE_TREES)

    steps = [
        CYKStepResponse(row=s.row, col=s.col, symbol=s.symbol, rule=s.rule, split=s.split)
        for s in result.steps
    ]

    return CYKParseResponse(
        success=result.success,
        matrix=result.matrix,
        steps=steps,
        parse_trees=result.parse_trees,
        failure_position=result.failure_position,
        tokens=tokens
    )


def _get_cnf_grammar(grammar_model: GrammarModel, db: Session) -> Grammar:
    cnf_rules = db.query(CNFRule).filter(CNFRule.grammar_id == grammar_model.id).all()

    if cnf_rules:
        productions = []
        for r in cnf_rules:
            rhs = json.loads(r.rhs)
            productions.append(Production(
                lhs=r.lhs,
                rhs=tuple(rhs),
                is_terminal=r.is_terminal,
                is_synthetic=r.is_synthetic
            ))
        return Grammar(start=grammar_model.start_symbol, productions=productions)

    productions = []
    for r in grammar_model.rules:
        rhs = json.loads(r.rhs)
        productions.append(Production(
            lhs=r.lhs,
            rhs=tuple(rhs),
            is_terminal=r.is_terminal,
            original_id=r.id
        ))
    original = Grammar(start=grammar_model.start_symbol, productions=productions)
    cnf = convert_to_cnf(original)

    for prod in cnf.productions:
        db.add(CNFRule(
            grammar_id=grammar_model.id,
            lhs=prod.lhs,
            rhs=json.dumps(list(prod.rhs)),
            is_terminal=prod.is_terminal,
            is_synthetic=prod.is_synthetic
        ))
    db.commit()

    return cnf
