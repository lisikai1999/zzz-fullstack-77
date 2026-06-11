from __future__ import annotations
from .grammar import Production, Grammar


_counter = 0


def _fresh_nt(prefix: str = "_X") -> str:
    global _counter
    _counter += 1
    return f"{prefix}{_counter}"


def _reset_counter() -> None:
    global _counter
    _counter = 0


def convert_to_cnf(grammar: Grammar) -> Grammar:
    _reset_counter()
    start = grammar.start
    prods = list(grammar.productions)

    start, prods = _eliminate_start_from_rhs(start, prods)
    prods = _isolate_terminals(prods)
    prods = _binarize(prods)
    prods = _eliminate_epsilon(prods, start)
    prods = _eliminate_unit(prods)

    return Grammar(start, prods)


def _eliminate_start_from_rhs(start: str, prods: list[Production]) -> tuple[str, list[Production]]:
    start_on_rhs = any(start in p.rhs for p in prods)
    if not start_on_rhs:
        return start, prods
    new_start = _fresh_nt("_S")
    new_prod = Production(lhs=new_start, rhs=(start,), is_terminal=False, is_synthetic=True)
    return new_start, [new_prod] + prods


def _isolate_terminals(prods: list[Production]) -> list[Production]:
    terminal_map: dict[str, str] = {}
    new_prods: list[Production] = []
    extra: list[Production] = []

    for p in prods:
        if p.is_terminal or len(p.rhs) == 1:
            new_prods.append(p)
            continue
        new_rhs = list(p.rhs)
        for i, sym in enumerate(new_rhs):
            is_lower = not sym[0].isupper() and not sym.startswith("_")
            if is_lower:
                if sym not in terminal_map:
                    nt = _fresh_nt("_T")
                    terminal_map[sym] = nt
                    extra.append(Production(lhs=nt, rhs=(sym,), is_terminal=True, is_synthetic=True))
                new_rhs[i] = terminal_map[sym]
        new_prods.append(Production(lhs=p.lhs, rhs=tuple(new_rhs), is_terminal=False,
                                    original_id=p.original_id, is_synthetic=p.is_synthetic))

    return new_prods + extra


def _binarize(prods: list[Production]) -> list[Production]:
    result: list[Production] = []
    for p in prods:
        if p.is_terminal or len(p.rhs) <= 2:
            result.append(p)
            continue
        symbols = list(p.rhs)
        current_lhs = p.lhs
        while len(symbols) > 2:
            new_nt = _fresh_nt("_B")
            result.append(Production(
                lhs=current_lhs, rhs=(symbols[0], new_nt),
                is_terminal=False, is_synthetic=(current_lhs != p.lhs),
                original_id=p.original_id
            ))
            symbols = symbols[1:]
            current_lhs = new_nt
        result.append(Production(
            lhs=current_lhs, rhs=tuple(symbols),
            is_terminal=False, is_synthetic=True, original_id=p.original_id
        ))
    return result


def _nullable_set(prods: list[Production]) -> set[str]:
    nullable: set[str] = set()
    for p in prods:
        if len(p.rhs) == 1 and p.rhs[0] == "":
            nullable.add(p.lhs)

    changed = True
    while changed:
        changed = False
        for p in prods:
            if p.lhs in nullable:
                continue
            if all(s in nullable for s in p.rhs):
                nullable.add(p.lhs)
                changed = True
    return nullable


def _eliminate_epsilon(prods: list[Production], start: str) -> list[Production]:
    nullable = _nullable_set(prods)
    if not nullable:
        return [p for p in prods if not (len(p.rhs) == 1 and p.rhs[0] == "")]

    result: list[Production] = []
    for p in prods:
        if len(p.rhs) == 1 and p.rhs[0] == "":
            continue
        nullable_positions = [i for i, s in enumerate(p.rhs) if s in nullable]
        from itertools import product as iter_product
        for combo in iter_product([True, False], repeat=len(nullable_positions)):
            new_rhs = list(p.rhs)
            for idx, include in zip(nullable_positions, combo):
                if not include:
                    new_rhs[idx] = None  # type: ignore
            filtered = tuple(s for s in new_rhs if s is not None)
            if not filtered:
                continue
            is_term = len(filtered) == 1 and (filtered[0] not in nullable and
                                               filtered[0][0].islower() and not filtered[0].startswith("_"))
            new_p = Production(lhs=p.lhs, rhs=filtered, is_terminal=is_term,
                               original_id=p.original_id, is_synthetic=p.is_synthetic)
            if new_p not in result:
                result.append(new_p)

    return result


def _eliminate_unit(prods: list[Production]) -> list[Production]:
    nonterminals = {p.lhs for p in prods}

    unit_pairs: set[tuple[str, str]] = set()
    for nt in nonterminals:
        unit_pairs.add((nt, nt))

    changed = True
    while changed:
        changed = False
        for p in prods:
            if not p.is_terminal and len(p.rhs) == 1 and p.rhs[0] in nonterminals:
                for a, b in list(unit_pairs):
                    if b == p.lhs:
                        pair = (a, p.rhs[0])
                        if pair not in unit_pairs:
                            unit_pairs.add(pair)
                            changed = True

    result: list[Production] = []
    for p in prods:
        if not p.is_terminal and len(p.rhs) == 1 and p.rhs[0] in nonterminals:
            continue
        result.append(p)

    extra: list[Production] = []
    for a, b in unit_pairs:
        if a == b:
            continue
        for p in result:
            if p.lhs == b:
                new_p = Production(lhs=a, rhs=p.rhs, is_terminal=p.is_terminal,
                                   original_id=p.original_id, is_synthetic=True)
                if new_p not in extra and new_p not in result:
                    extra.append(new_p)

    return result + extra
