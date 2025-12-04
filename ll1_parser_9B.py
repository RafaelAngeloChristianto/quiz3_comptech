# ll1_parser_new_grammar.py
from anytree import Node, RenderTree

START_SYMBOL = "S"

NONTERMINALS = {"S", "A", "B"}
TERMINALS = {"b", "d", "e", "f"}

PARSE_TABLE = {
    "A": {
        "d": ["d"]
    },
    "B": {
        "d": ["d"]
    }
}

# ======================================================
# LL(1) PARSER (supports lookahead-peeking for S)
# ======================================================

def parse_ll1(tokens, verbose=False):
    if not tokens or tokens[-1] != "$":
        tokens = tokens + ["$"]

    stack = ["$", START_SYMBOL]
    idx = 0
    step = 1

    if verbose:
        print(f"{'Step':<4} {'Stack':<20} {'Input':<20} Action")
        print("-" * 60)

    while True:
        top = stack[-1]
        look = tokens[idx]

        if verbose:
            print(f"{step:<4} {' '.join(stack):<20} {' '.join(tokens[idx:]):<20}", end="")

        # ACCEPT
        if top == "$" and look == "$":
            if verbose:
                print("ACCEPT")
            return "ACCEPT"

        # Terminal
        if top in TERMINALS or top == "$":
            if top == look:
                stack.pop()
                idx += 1
                if verbose:
                    print(f"match '{top}'")
            else:
                if verbose:
                    print(f"ERROR (expected {top})")
                return "ERROR"

        # Nonterminal
        elif top in NONTERMINALS:

            # Special handling for S (need 2nd lookahead)
            if top == "S":
                if look != "b":
                    if verbose:
                        print("ERROR (expected b)")
                    return "ERROR"

                # peek ahead
                if idx + 2 >= len(tokens):
                    if verbose:
                        print("ERROR (not enough tokens)")
                    return "ERROR"

                second = tokens[idx + 1]  # should be "d"
                third = tokens[idx + 2]   # e or f

                if second != "d":
                    if verbose:
                        print("ERROR (expected d after b)")
                    return "ERROR"

                stack.pop()

                if third == "e":
                    rhs = ["b", "A", "e"]
                elif third == "f":
                    rhs = ["b", "B", "f"]
                else:
                    if verbose:
                        print("ERROR (expected e or f)")
                    return "ERROR"

                for sym in reversed(rhs):
                    stack.append(sym)

                if verbose:
                    print(f"S -> {' '.join(rhs)}")

            else:
                rule = PARSE_TABLE[top].get(look)
                if rule is None:
                    if verbose:
                        print(f"ERROR (no rule for {top}, {look})")
                    return "ERROR"

                stack.pop()
                for sym in reversed(rule):
                    stack.append(sym)

                if verbose:
                    print(f"{top} -> {' '.join(rule)}")

        step += 1


# ======================================================
# PARSE TREE (same logic as parser)
# ======================================================

def build_tree(tokens):
    if not tokens or tokens[-1] != "$":
        tokens = tokens + ["$"]

    stack = []
    nodestack = []

    root = Node("S")
    stack.append("S")
    nodestack.append(root)

    idx = 0

    while stack:
        top = stack.pop()
        node = nodestack.pop()
        look = tokens[idx]

        # Terminal
        if top in TERMINALS:
            if top == look:
                node.name = top
                idx += 1
                continue
            else:
                raise ValueError(f"ERROR building tree: expected {top}, got {look}")

        # Nonterminal S (special)
        if top == "S":
            if look != "b":
                raise ValueError("ERROR: S must start with b")

            second = tokens[idx + 1]
            third = tokens[idx + 2]

            if second != "d":
                raise ValueError("ERROR: Expected d after b")

            if third == "e":
                rhs = ["b", "A", "e"]
            elif third == "f":
                rhs = ["b", "B", "f"]
            else:
                raise ValueError("ERROR: Expected e or f")

            # push children
            for sym in reversed(rhs):
                stack.append(sym)
                child = Node(sym, parent=node)
                nodestack.append(child)

            continue

        # A or B
        rule = PARSE_TABLE[top].get(look)
        if rule is None:
            raise ValueError(f"ERROR: No rule for {top} with lookahead {look}")

        for sym in reversed(rule):
            stack.append(sym)
            child = Node(sym, parent=node)
            nodestack.append(child)

    return root


def show_tree(root):
    print("\n=== Parse Tree ===")
    for pre, fill, node in RenderTree(root):
        print(f"{pre}{node.name}")


# ======================================================
# MAIN TESTS
# ======================================================

if __name__ == "__main__":
    good = ["b", "d", "e", "$"]
    bad = ["b", "d", "e", "f", "$"]

    print("\n=== LEGITIMATE TEST (LL1 steps) ===")
    print(parse_ll1(good, verbose=True))

    print("\n=== LEGITIMATE PARSE TREE ===")
    show_tree(build_tree(good))

    print("\n=== ILLEGITIMATE TEST (LL1 steps) ===")
    print(parse_ll1(bad, verbose=True))

    print("\n=== ILLEGITIMATE PARSE TREE ===")
    try:
        show_tree(build_tree(bad))
    except Exception as e:
        print(e)
