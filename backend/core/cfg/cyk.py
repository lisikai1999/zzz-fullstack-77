from __future__ import annotations
from dataclasses import dataclass
from .grammar import Grammar, Production


@dataclass
class Backpointer:
    rule: Production
    split: int | None = None
    left: tuple[int, int, str] | None = None
    right: tuple[int, int, str] | None = None


@dataclass
class CYKStep:
    row: int
    col: int
    symbol: str
    rule: str
    split: int | None = None


@dataclass
class CYKResult:
    success: bool
    matrix: list[list[list[str]]]
    steps: list[CYKStep]
    parse_trees: list[dict]
    failure_position: int | None


def cyk_parse(grammar: Grammar, tokens: list[str], max_trees: int = 50) -> CYKResult:
    n = len(tokens)
    if n == 0:
        return CYKResult(success=False, matrix=[], steps=[], parse_trees=[], failure_position=0)

    table: list[list[dict[str, list[Backpointer]]]] = [
        [{} for _ in range(n)] for _ in range(n)
    ]
    steps: list[CYKStep] = []

    for s in range(n):
        word = tokens[s]
        for nt in grammar.lookup_terminal(word):
            prod = _find_terminal_rule(grammar, nt, word)
            bp = Backpointer(rule=prod)
            table[0][s].setdefault(nt, []).append(bp)
            steps.append(CYKStep(row=0, col=s, symbol=nt, rule=str(prod)))

    for length in range(2, n + 1):
        row = length - 1
        for s in range(n - length + 1):
            for split in range(1, length):
                left_row = split - 1
                right_row = length - split - 1
                right_s = s + split

                for b_sym in table[left_row][s]:
                    for c_sym in table[right_row][right_s]:
                        for prod in grammar.lookup_binary(b_sym, c_sym):
                            a_sym = prod.lhs
                            bp = Backpointer(
                                rule=prod,
                                split=split,
                                left=(left_row, s, b_sym),
                                right=(right_row, right_s, c_sym)
                            )
                            table[row][s].setdefault(a_sym, []).append(bp)
                            steps.append(CYKStep(
                                row=row, col=s, symbol=a_sym,
                                rule=str(prod), split=split
                            ))

    success = grammar.start in table[n - 1][0]
    failure_position = None if success else _find_earliest_failure(table, tokens, grammar)

    trees: list[dict] = []
    if success:
        trees = _extract_all_trees(table, n - 1, 0, grammar.start, tokens, max_trees)

    matrix = _table_to_matrix(table, n)

    return CYKResult(
        success=success,
        matrix=matrix,
        steps=steps,
        parse_trees=trees,
        failure_position=failure_position
    )


def _find_terminal_rule(grammar: Grammar, nt: str, word: str) -> Production:
    for p in grammar.productions_for(nt):
        if p.is_terminal and p.rhs[0] == word:
            return p
    return Production(lhs=nt, rhs=(word,), is_terminal=True)


def _find_earliest_failure(
    table: list[list[dict[str, list[Backpointer]]]],
    tokens: list[str],
    grammar: Grammar
) -> int:
    """
    精确定位最早无法推导的 token 位置。
    策略:
    1. 找到第一个完全无法识别的 token（对角线为空，即没有任何词类）
    2. 如果所有 token 都可识别，找最早的位置 i 使得不存在任何跨越 i 和 i+1
       边界的非终结符 span（即位置 i 和 i+1 之间无法合并）。
    3. 如果上述都没找到，找从位置 0 开始能覆盖的最大跨度，其右边界即失败位置。
    """
    n = len(tokens)

    # Phase 1: 第一个无法识别的 token
    for i in range(n):
        if not table[0][i]:
            return i

    # Phase 2: 找最早的"断裂点"——位置 i 使得没有任何 span 同时覆盖 i 和 i+1
    # 即不存在 (row, col) 使得 col <= i < col + row + 1 且 table[row][col] 非空
    for i in range(n - 1):
        has_crossing_span = False
        for length in range(2, n + 1):
            row = length - 1
            for col in range(max(0, i - row), i + 1):
                if col + row < n and col <= i and col + row >= i + 1:
                    if table[row][col]:
                        has_crossing_span = True
                        break
            if has_crossing_span:
                break
        if not has_crossing_span:
            return i + 1

    # Phase 3: 从 0 开始能覆盖的最长前缀
    max_reachable = 0
    for row in range(n):
        if table[row][0]:
            max_reachable = max(max_reachable, row + 1)
    if max_reachable < n:
        return max_reachable

    return n - 1


def _extract_all_trees(
    table: list[list[dict[str, list[Backpointer]]]],
    row: int, col: int, symbol: str,
    tokens: list[str], max_trees: int
) -> list[dict]:
    if row == 0:
        return [{"label": symbol, "children": [{"label": tokens[col]}]}]

    all_trees: list[dict] = []
    for bp in table[row][col].get(symbol, []):
        if bp.left is None or bp.right is None:
            continue
        left_trees = _extract_all_trees(
            table, bp.left[0], bp.left[1], bp.left[2], tokens, max_trees
        )
        right_trees = _extract_all_trees(
            table, bp.right[0], bp.right[1], bp.right[2], tokens, max_trees
        )
        for lt in left_trees:
            for rt in right_trees:
                all_trees.append({
                    "label": symbol,
                    "rule": str(bp.rule),
                    "children": [lt, rt]
                })
                if len(all_trees) >= max_trees:
                    return all_trees
        if len(all_trees) >= max_trees:
            return all_trees

    return all_trees


def _table_to_matrix(
    table: list[list[dict[str, list[Backpointer]]]], n: int
) -> list[list[list[str]]]:
    matrix: list[list[list[str]]] = []
    for row in range(n):
        matrix_row: list[list[str]] = []
        for col in range(n):
            if col < n - row:
                matrix_row.append(list(table[row][col].keys()))
            else:
                matrix_row.append([])
        matrix.append(matrix_row)
    return matrix
