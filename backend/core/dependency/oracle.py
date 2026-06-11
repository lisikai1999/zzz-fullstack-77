from __future__ import annotations
from .state import ParserState, Arc, initial_state
from .transition import Action, is_valid, apply_action, _has_head


def static_oracle(state: ParserState, gold_arcs: list[Arc]) -> tuple[Action, str]:
    """
    Arc-eager static oracle:
    1. LEFT_ARC:  如果 gold 中存在弧 buffer[0] → stack[-1]，且栈顶尚无 head
    2. RIGHT_ARC: 如果 gold 中存在弧 stack[-1] → buffer[0]
    3. REDUCE:    如果栈顶已有 head，且不再需要作为 buffer 中任何词的 head
    4. SHIFT:     其他情况
    """
    if len(state.stack) == 0 or len(state.buffer) == 0:
        # 只有 REDUCE 或终止可能
        if len(state.stack) > 0 and state.stack[-1] != 0 and _has_head(state, state.stack[-1]):
            return Action.REDUCE, ""
        if len(state.buffer) > 0:
            return Action.SHIFT, ""
        return Action.REDUCE, ""

    top = state.stack[-1]
    front = state.buffer[0]

    # 1. LEFT_ARC: gold 有弧 front → top
    if top != 0 and not _has_head(state, top):
        for arc in gold_arcs:
            if arc.head == front and arc.dep == top:
                return Action.LEFT_ARC, arc.relation

    # 2. RIGHT_ARC: gold 有弧 top → front，且 front 尚无 head
    if not _has_head(state, front):
        for arc in gold_arcs:
            if arc.head == top and arc.dep == front:
                return Action.RIGHT_ARC, arc.relation

    # 3. REDUCE: 栈顶已有 head，且栈顶不再需要与 buffer 中任何剩余词建立 head 关系
    if top != 0 and _has_head(state, top):
        needs_to_be_head = any(
            arc.head == top and arc.dep in state.buffer
            for arc in gold_arcs
        )
        if not needs_to_be_head:
            return Action.REDUCE, ""

    # 4. SHIFT
    return Action.SHIFT, ""


def parse_with_oracle(tokens: list[str], gold_arcs: list[Arc]) -> dict:
    n = len(tokens)
    state = initial_state(n)

    history: list[dict] = []
    history.append({
        **state.to_dict(),
        "action": "INIT",
        "relation": None,
        "is_valid": True,
        "violation": None
    })

    max_steps = 4 * n + 10
    step_count = 0
    while not state.is_terminal() and step_count < max_steps:
        action, relation = static_oracle(state, gold_arcs)
        valid, violation = is_valid(state, action)
        if not valid:
            history.append({
                **state.to_dict(),
                "action": action.value,
                "relation": relation or None,
                "is_valid": False,
                "violation": violation
            })
            break
        state = apply_action(state, action, relation)
        history.append({
            **state.to_dict(),
            "action": action.value,
            "relation": relation or None,
            "is_valid": True,
            "violation": None
        })
        step_count += 1

    crossings = check_projectivity(state.arcs)

    return {
        "sentence": tokens,
        "steps": history,
        "final_arcs": [a.to_dict() for a in state.arcs],
        "is_projective": len(crossings) == 0,
        "crossing_arcs": crossings
    }


def validate_user_action(
    state: ParserState, action: Action, relation: str, gold_arcs: list[Arc]
) -> dict:
    valid, violation = is_valid(state, action)
    oracle_action, oracle_relation = static_oracle(state, gold_arcs)
    is_oracle_recommended = (action == oracle_action and
                             (not relation or relation == oracle_relation))

    return {
        "is_valid": valid,
        "violation": violation,
        "is_oracle_recommended": is_oracle_recommended,
        "oracle_action": oracle_action.value,
        "oracle_relation": oracle_relation
    }


def check_projectivity(arcs: list[Arc]) -> list[dict]:
    violations = []
    arc_list = list(arcs)
    for i in range(len(arc_list)):
        a1 = arc_list[i]
        s1_min = min(a1.head, a1.dep)
        s1_max = max(a1.head, a1.dep)
        for j in range(i + 1, len(arc_list)):
            a2 = arc_list[j]
            s2_min = min(a2.head, a2.dep)
            s2_max = max(a2.head, a2.dep)
            if s1_min < s2_min < s1_max < s2_max or s2_min < s1_min < s2_max < s1_max:
                violations.append({
                    "arc1": a1.to_dict(),
                    "arc2": a2.to_dict()
                })
    return violations
