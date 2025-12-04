# ==================================
# LR PARSER FOR:
# B → { L }
# L → S L | ε
# S → x ;
# ==================================

PRODUCTIONS = [
    ("B'", ["B"]),          # 0
    ("B",  ["{", "L", "}"]),# 1
    ("L",  ["S", "L"]),     # 2
    ("L",  []),             # 3  epsilon
    ("S",  ["x", ";"])      # 4
]

# -----------------------
# ACTION TABLE (fixed)
# -----------------------
ACTION = {
    0: { "{": ("shift", 1) },
    1: { "x": ("shift", 5), "}": ("reduce", 3) },
    2: { "$": ("accept",) },
    3: { "}": ("shift", 8) },
    4: { "x": ("shift", 5), "}": ("reduce", 3) },
    5: { ";": ("shift", 9) },
    6: { "x": ("shift", 5), "}": ("reduce", 2) },
    7: { "}": ("reduce", 3) },
    8: { "$": ("reduce", 1) },
    9: { "x": ("reduce", 4), ";": ("reduce", 4), "}": ("reduce", 4) },
}

# -----------------------
# GOTO TABLE (fixed)
# -----------------------
GOTO = {
    0: {"B": 2},     # Accept after B
    1: {"L": 3, "S": 4},
    4: {"L": 7, "S": 6},
    6: {"L": 7, "S": 6},
    7: {},           # epsilon reduces here
    3: {},           
    8: {},           # reduce B
}


def parse_lr(tokens, verbose=False):
    if tokens[-1] != "$":
        tokens = tokens + ["$"]

    stack = [0]
    idx = 0
    step = 1

    if verbose:
        print(f"{'Step':<4} {'States':<15} {'Input':<20} Action")
        print("-" * 60)

    while True:
        state = stack[-1]
        look = tokens[idx]
        action = ACTION.get(state, {}).get(look)

        if verbose:
            print(f"{step:<4} {' '.join(map(str, stack)):<15} "
                  f"{' '.join(tokens[idx:]):<20}", end=" ")

        if action is None:
            if verbose:
                print(f"ERROR (no ACTION for state {state}, token '{look}')")
            return "ERROR"

        if action[0] == "shift":
            next_state = action[1]
            stack.append(next_state)
            idx += 1
            if verbose:
                print(f"SHIFT {next_state}")

        elif action[0] == "reduce":
            prod = action[1]
            lhs, rhs = PRODUCTIONS[prod]
            for _ in rhs:
                stack.pop()

            top = stack[-1]
            if lhs not in GOTO[top]:
                if verbose:
                    print(f"ERROR (no GOTO from state {top} on {lhs})")
                return "ERROR"

            stack.append(GOTO[top][lhs])
            if verbose:
                print(f"REDUCE {lhs}->{rhs} (goto {GOTO[top][lhs]})")

        elif action[0] == "accept":
            if verbose:
                print("ACCEPT")
            return "ACCEPT"

        step += 1


# -----------------------
# TEST CASES
# -----------------------

print("Legitimate:", parse_lr(['{','x',';','x',';','}'], verbose=True))
print()
print("Illegitimate:", parse_lr(['{','x','x',';','}'], verbose=True))
