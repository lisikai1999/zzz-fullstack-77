from __future__ import annotations
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Arc:
    head: int
    dep: int
    relation: str

    def to_dict(self) -> dict:
        return {"head": self.head, "dep": self.dep, "relation": self.relation}


@dataclass
class ParserState:
    stack: list[int] = field(default_factory=lambda: [0])
    buffer: list[int] = field(default_factory=list)
    arcs: list[Arc] = field(default_factory=list)
    step: int = 0

    def is_terminal(self) -> bool:
        return len(self.buffer) == 0 and len(self.stack) == 1

    def copy(self) -> ParserState:
        return ParserState(
            stack=list(self.stack),
            buffer=list(self.buffer),
            arcs=list(self.arcs),
            step=self.step
        )

    def to_dict(self) -> dict:
        return {
            "step": self.step,
            "stack": list(self.stack),
            "buffer": list(self.buffer),
            "arcs": [a.to_dict() for a in self.arcs]
        }


def initial_state(num_tokens: int) -> ParserState:
    return ParserState(
        stack=[0],
        buffer=list(range(1, num_tokens + 1)),
        arcs=[]
    )
