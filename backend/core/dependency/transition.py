from __future__ import annotations
from enum import Enum
from .state import ParserState, Arc


class Action(str, Enum):
    SHIFT = "SHIFT"
    LEFT_ARC = "LEFT_ARC"
    RIGHT_ARC = "RIGHT_ARC"
    REDUCE = "REDUCE"


def is_valid(state: ParserState, action: Action) -> tuple[bool, str | None]:
    """
    Arc-eager 四动作合法性检测。
    SHIFT:     buffer 非空，且栈顶（如果存在）不能是已有 head 但还未处理完的节点
    LEFT_ARC:  栈非空，栈顶 != ROOT，栈顶尚未被分配 head
    RIGHT_ARC: 栈非空，buffer 非空，buffer[0] 尚未被分配 head
    REDUCE:    栈非空，栈顶 != ROOT，栈顶已经被分配了 head
    """
    if action == Action.SHIFT:
        if len(state.buffer) == 0:
            return False, "缓冲区为空，无法执行 Shift"
        return True, None

    elif action == Action.LEFT_ARC:
        if len(state.stack) == 0:
            return False, "栈为空，无法执行 Left-Arc"
        top = state.stack[-1]
        if top == 0:
            return False, "不能将 ROOT 作为依存词（ROOT 不能有 head）"
        if _has_head(state, top):
            return False, f"栈顶词 {top} 已有 head，不能再执行 Left-Arc"
        if len(state.buffer) == 0:
            return False, "缓冲区为空，无法执行 Left-Arc"
        return True, None

    elif action == Action.RIGHT_ARC:
        if len(state.stack) == 0:
            return False, "栈为空，无法执行 Right-Arc"
        if len(state.buffer) == 0:
            return False, "缓冲区为空，无法执行 Right-Arc"
        front = state.buffer[0]
        if _has_head(state, front):
            return False, f"缓冲区首词 {front} 已有 head，不能再执行 Right-Arc"
        return True, None

    elif action == Action.REDUCE:
        if len(state.stack) == 0:
            return False, "栈为空，无法执行 Reduce"
        top = state.stack[-1]
        if top == 0:
            return False, "不能对 ROOT 执行 Reduce"
        if not _has_head(state, top):
            return False, f"栈顶词 {top} 尚无 head，不能 Reduce（必须先建立依存关系）"
        return True, None

    return False, "未知动作"


def _has_head(state: ParserState, token_idx: int) -> bool:
    return any(arc.dep == token_idx for arc in state.arcs)


def apply_action(state: ParserState, action: Action, relation: str = "dep") -> ParserState:
    """
    Arc-eager 转移操作：
    SHIFT:     buffer[0] 入栈
    LEFT_ARC:  建弧 buffer[0] → stack[-1]，弹出栈顶
    RIGHT_ARC: 建弧 stack[-1] → buffer[0]，buffer[0] 入栈
    REDUCE:    弹出栈顶（栈顶必须已有 head）
    """
    new_state = state.copy()
    new_state.step = state.step + 1

    if action == Action.SHIFT:
        new_state.stack.append(new_state.buffer.pop(0))

    elif action == Action.LEFT_ARC:
        head = new_state.buffer[0]
        dep = new_state.stack.pop()
        new_state.arcs.append(Arc(head=head, dep=dep, relation=relation))

    elif action == Action.RIGHT_ARC:
        head = new_state.stack[-1]
        dep = new_state.buffer.pop(0)
        new_state.arcs.append(Arc(head=head, dep=dep, relation=relation))
        new_state.stack.append(dep)

    elif action == Action.REDUCE:
        new_state.stack.pop()

    return new_state


def get_available_actions(state: ParserState) -> list[dict]:
    results = []
    for action in Action:
        valid, reason = is_valid(state, action)
        results.append({
            "action": action.value,
            "valid": valid,
            "reason": reason
        })
    return results
