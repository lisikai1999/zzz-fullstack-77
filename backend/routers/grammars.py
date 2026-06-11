import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Grammar, ProductionRule, CNFRule
from ..schemas import (
    GrammarCreate, GrammarUpdate, GrammarResponse, GrammarListItem, RuleResponse
)
from ..core.cfg.grammar import Grammar as CFGGrammar, Production
from ..core.cfg.cnf import convert_to_cnf

router = APIRouter(prefix="/api/grammars", tags=["grammars"])


@router.get("", response_model=list[GrammarListItem])
def list_grammars(db: Session = Depends(get_db)):
    return db.query(Grammar).all()


@router.post("", response_model=GrammarResponse)
def create_grammar(data: GrammarCreate, db: Session = Depends(get_db)):
    grammar = Grammar(
        name=data.name,
        description=data.description,
        start_symbol=data.start_symbol
    )
    db.add(grammar)
    db.flush()

    for rule in data.rules:
        db.add(ProductionRule(
            grammar_id=grammar.id,
            lhs=rule.lhs,
            rhs=json.dumps(rule.rhs),
            is_terminal=rule.is_terminal
        ))
    db.commit()
    db.refresh(grammar)
    return _grammar_to_response(grammar)


@router.get("/{grammar_id}", response_model=GrammarResponse)
def get_grammar(grammar_id: int, db: Session = Depends(get_db)):
    grammar = db.query(Grammar).filter(Grammar.id == grammar_id).first()
    if not grammar:
        raise HTTPException(status_code=404, detail="语法不存在")
    return _grammar_to_response(grammar)


@router.put("/{grammar_id}", response_model=GrammarResponse)
def update_grammar(grammar_id: int, data: GrammarUpdate, db: Session = Depends(get_db)):
    grammar = db.query(Grammar).filter(Grammar.id == grammar_id).first()
    if not grammar:
        raise HTTPException(status_code=404, detail="语法不存在")

    if data.name is not None:
        grammar.name = data.name
    if data.description is not None:
        grammar.description = data.description
    if data.start_symbol is not None:
        grammar.start_symbol = data.start_symbol

    if data.rules is not None:
        db.query(ProductionRule).filter(ProductionRule.grammar_id == grammar_id).delete()
        db.query(CNFRule).filter(CNFRule.grammar_id == grammar_id).delete()
        for rule in data.rules:
            db.add(ProductionRule(
                grammar_id=grammar_id,
                lhs=rule.lhs,
                rhs=json.dumps(rule.rhs),
                is_terminal=rule.is_terminal
            ))

    db.commit()
    db.refresh(grammar)
    return _grammar_to_response(grammar)


@router.delete("/{grammar_id}")
def delete_grammar(grammar_id: int, db: Session = Depends(get_db)):
    grammar = db.query(Grammar).filter(Grammar.id == grammar_id).first()
    if not grammar:
        raise HTTPException(status_code=404, detail="语法不存在")
    db.delete(grammar)
    db.commit()
    return {"message": "已删除"}


@router.post("/{grammar_id}/cnf")
def generate_cnf(grammar_id: int, db: Session = Depends(get_db)):
    grammar = db.query(Grammar).filter(Grammar.id == grammar_id).first()
    if not grammar:
        raise HTTPException(status_code=404, detail="语法不存在")

    cfg = _db_grammar_to_cfg(grammar)
    cnf = convert_to_cnf(cfg)

    db.query(CNFRule).filter(CNFRule.grammar_id == grammar_id).delete()
    for prod in cnf.productions:
        db.add(CNFRule(
            grammar_id=grammar_id,
            lhs=prod.lhs,
            rhs=json.dumps(list(prod.rhs)),
            is_terminal=prod.is_terminal,
            is_synthetic=prod.is_synthetic
        ))
    db.commit()

    return {
        "start_symbol": cnf.start,
        "rules": [
            {"lhs": p.lhs, "rhs": list(p.rhs), "is_terminal": p.is_terminal, "is_synthetic": p.is_synthetic}
            for p in cnf.productions
        ]
    }


def _grammar_to_response(grammar: Grammar) -> GrammarResponse:
    rules = []
    for r in grammar.rules:
        rules.append(RuleResponse(
            id=r.id,
            lhs=r.lhs,
            rhs=json.loads(r.rhs),
            is_terminal=r.is_terminal
        ))
    return GrammarResponse(
        id=grammar.id,
        name=grammar.name,
        description=grammar.description,
        start_symbol=grammar.start_symbol,
        rules=rules
    )


def _db_grammar_to_cfg(grammar: Grammar) -> CFGGrammar:
    productions = []
    for r in grammar.rules:
        rhs = json.loads(r.rhs)
        productions.append(Production(
            lhs=r.lhs,
            rhs=tuple(rhs),
            is_terminal=r.is_terminal,
            original_id=r.id
        ))
    return CFGGrammar(start=grammar.start_symbol, productions=productions)
