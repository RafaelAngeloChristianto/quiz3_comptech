# lr_parser_template.py

# ===========================
# LR TABLE-DRIVEN PARSER
# ===========================

# PRODUCTIONS[i] = (LHS, RHS_list)

PRODUCTIONS: list[tuple[str, list[str]]] = [
    ("S'", ["S"]),        # 0  augmented
    ("S", ["b", "A", "e"]),# 1
    ("S", ["b", "B", "f"]),# 2
    ("A", ["d"]),         # 3
    ("B", ["d"]),         # 4
]

# ACTION[state][terminal] = ('shift', next_state)
#                         | ('reduce', prod_index)
#                         | ('accept',)

ACTION: dict[int, dict[str, tuple]] = {
    # state 0 = I0
    0: {
        "b": ("shift", 1),
    },
    # state 1 = I1
    1: {
        "d": ("shift", 4),
    },
    # state 2 = I2 (S -> b A • e)
    2: {
        "e": ("shift", 5),
    },
    # state 3 = I3 (S -> b B • f)
    3: {
        "f": ("shift", 6),
    },
    # state 4 = I4 (A -> d • , B -> d •)
    # reduce A->d on FOLLOW(A) = { e }
    # reduce B->d on FOLLOW(B) = { f }
    4: {
        "e": ("reduce", 3),  # reduce A -> d
        "f": ("reduce", 4),  # reduce B -> d
    },
    # state 5 = I5 (S -> b A e •)  completed prod 1
    # reduce S->b A e on FOLLOW(S) = { $ }
    5: {
        "$": ("reduce", 1),
    },
    # state 6 = I6 (S -> b B f •)  completed prod 2
    # reduce S-> b B f on FOLLOW(S) = { $ }
    6: {
        "$": ("reduce", 2),
    },
    # state 7 = I7 (S' -> S •)  accept on $
    7: {
        "$": ("accept",),
    },
}

# GOTO[state][nonterminal] = next_state
GOTO: dict[int, dict[str, int]] = {
    0: {"S": 7},
    1: {"A": 2, "B": 3},
    # others have no GOTO rows needed for this grammar
}

def parse_lr(tokens: list[str], verbose: bool = False) -> str:
    """Generic bottom-up LR parser (SLR for this table).
    tokens: list of tokens, e.g. ['b','d','e']
    Returns "ACCEPT" or "ERROR".
    """
    if not tokens or tokens[-1] != '$':
        tokens = tokens + ['$']

    stack = [0]  # state stack
    idx = 0      # input pointer
    step = 1

    if verbose:
        print(f"{'Step':<4} {'States':<15} {'Input':<20} Action")
        print("-" * 60)

    while True:
        state = stack[-1]
        lookahead = tokens[idx]

        if verbose:
            stack_str = ' '.join(map(str, stack))
            input_str = ' '.join(tokens[idx:])
            state_actions = ACTION.get(state, {})
            action = state_actions.get(lookahead)
        else:
            action = ACTION.get(state, {}).get(lookahead)

        if action is None:
            if verbose:
                print(f"{step:<4} {stack_str:<15} {input_str:<20} "
                      f"ERROR (no ACTION for state {state}, token '{lookahead}')")
            return "ERROR"

        kind = action[0]

        if kind == 'shift':
            next_state = action[1]
            stack.append(next_state)
            idx += 1
            if verbose:
                print(f"{step:<4} {stack_str:<15} {input_str:<20} SHIFT {next_state}")

        elif kind == 'reduce':
            prod_index = action[1]
            lhs, rhs = PRODUCTIONS[prod_index]
            rhs_len = len(rhs)

            for _ in range(rhs_len):
                stack.pop()

            top_state = stack[-1]
            goto_row = GOTO.get(top_state, {})
            next_state = goto_row.get(lhs)

            if next_state is None:
                if verbose:
                    print(f"{step:<4} {stack_str:<15} {input_str:<20} "
                          f"ERROR (no GOTO from state {top_state} on {lhs})")
                return "ERROR"

            stack.append(next_state)

            if verbose:
                prod_str = f"{lhs} -> {' '.join(rhs)}"
                print(f"{step:<4} {stack_str:<15} {input_str:<20} "
                      f"REDUCE by {prod_str} (goto {next_state})")

        elif kind == 'accept':
            if verbose:
                print(f"{step:<4} {stack_str:<15} {input_str:<20} ACCEPT")
            return "ACCEPT"

        else:
            if verbose:
                print(f"{step:<4} {stack_str:<15} {input_str:<20} "
                      f"ERROR (unknown action '{kind}')")
            return "ERROR"

        step += 1


if __name__ == "__main__":
    # Tests
    print("Test 1 — legitimate input: 'b d e'  (expect ACCEPT)")
    res1 = parse_lr(['b', 'd', 'e'], verbose=True)
    print("Result:", res1)
    print()

    print("Test 2 — illegitimate input: 'b d e f'  (expect ERROR)")
    res2 = parse_lr(['b', 'd', 'e', 'f'], verbose=True)
    print("Result:", res2)
