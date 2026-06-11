from __future__ import annotations
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Production:
    lhs: str
    rhs: tuple[str, ...]
    is_terminal: bool
    original_id: int | None = None
    is_synthetic: bool = False

    def __str__(self) -> str:
        return f"{self.lhs} -> {' '.join(self.rhs)}"


class Grammar:
    def __init__(self, start: str, productions: list[Production]):
        self.start = start
        self.productions = list(productions)
        self._by_lhs: dict[str, list[Production]] = {}
        self._by_rhs_pair: dict[tuple[str, str], list[Production]] = {}
        self._terminal_map: dict[str, list[str]] = {}
        self._nonterminals: set[str] = set()
        self._terminals: set[str] = set()
        self._build_indices()

    def _build_indices(self) -> None:
        for p in self.productions:
            self._nonterminals.add(p.lhs)
            self._by_lhs.setdefault(p.lhs, []).append(p)
            if p.is_terminal:
                word = p.rhs[0]
                self._terminals.add(word)
                self._terminal_map.setdefault(word, []).append(p.lhs)
            elif len(p.rhs) == 2:
                key = (p.rhs[0], p.rhs[1])
                self._by_rhs_pair.setdefault(key, []).append(p)

    @property
    def nonterminals(self) -> set[str]:
        return self._nonterminals

    @property
    def terminals(self) -> set[str]:
        return self._terminals

    def productions_for(self, lhs: str) -> list[Production]:
        return self._by_lhs.get(lhs, [])

    def lookup_terminal(self, word: str) -> list[str]:
        return self._terminal_map.get(word, [])

    def lookup_binary(self, b: str, c: str) -> list[Production]:
        return self._by_rhs_pair.get((b, c), [])

    def is_cnf(self) -> bool:
        for p in self.productions:
            if p.is_terminal:
                if len(p.rhs) != 1:
                    return False
            else:
                if len(p.rhs) != 2:
                    return False
                if p.rhs[0] not in self._nonterminals or p.rhs[1] not in self._nonterminals:
                    return False
        return True
