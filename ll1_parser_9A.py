# ll1_parser_9A.py
# ===========================
# LL(1) TABLE-DRIVEN PARSER + PARSE TREE
# ===========================

from anytree import Node, RenderTree

START_SYMBOL = 'B'  # Start symbol of Grammar 9A

NONTERMINALS = {'B', 'L', 'S'}
TERMINALS = {'{', '}', 'x', ';'}

# LL(1) parse table for Grammar 9A:
# 1. B → { L }
# 2. L → S L | ε
# 3. S → x ;

PARSE_TABLE = {
    'B': {
        '{': ['{', 'L', '}']
    },

    'L': {
        'x': ['S', 'L'],
        '}': ['ε']           # epsilon production
    },

    'S': {
        'x': ['x', ';']
    }
}

# ============================================================
# LL(1) PARSER (YOUR ORIGINAL CODE – UNTOUCHED)
# ============================================================

def parse_ll1(tokens: list[str], verbose: bool = False) -> str:
    """
    LL(1) table-driven predictive parser.
    tokens: list of tokens, e.g. ['i', '+', 'i', '$']
    Returns "ACCEPT" or "ERROR".
    """

    # ensure end marker
    if not tokens or tokens[-1] != '$':
        tokens = tokens + ['$']

    stack = ['$', START_SYMBOL]
    idx = 0  # index into tokens
    step = 1

    if verbose:
        print(f"{'Step':<4} {'Stack':<20} {'Input':<20} Action")
        print("-" * 60)

    while True:
        top = stack[-1]
        lookahead = tokens[idx]

        if verbose:
            stack_str = ' '.join(stack)
            input_str = ' '.join(tokens[idx:])

        # ACCEPT condition
        if top == '$' and lookahead == '$':
            if verbose:
                print(f"{step:<4} {stack_str:<20} {input_str:<20} ACCEPT")
            return "ACCEPT"

        # If top is terminal
        if top in TERMINALS or top == '$':
            if top == lookahead:
                stack.pop()
                idx += 1
                if verbose:
                    print(f"{step:<4} {stack_str:<20} {input_str:<20} match '{top}'")
            else:
                if verbose:
                    print(f"{step:<4} {stack_str:<20} {input_str:<20} ERROR (expected '{top}')")
                return "ERROR"

        # If top is nonterminal
        elif top in NONTERMINALS:
            table_row = PARSE_TABLE.get(top, {})
            production = table_row.get(lookahead)

            if production is None:
                if verbose:
                    print(
                        f"{step:<4} {stack_str:<20} {input_str:<20} ERROR (no rule for {top}, {lookahead})"
                    )
                return "ERROR"

            stack.pop()
            rhs = production

            # epsilon means "do nothing"
            if not (len(rhs) == 1 and rhs[0] == 'ε'):
                for symbol in reversed(rhs):
                    stack.append(symbol)

            if verbose:
                prod_str = f"{top} -> {' '.join(rhs)}"
                print(f"{step:<4} {stack_str:<20} {input_str:<20} {prod_str}")

        else:
            if verbose:
                print(
                    f"{step:<4} {stack_str:<20} {input_str:<20} ERROR (unknown symbol '{top}')"
                )
            return "ERROR"

        step += 1


# ============================================================
# PARSE TREE BUILDER (NEW)
# ============================================================

def build_tree(tokens):
    """Returns root node of parse tree (or raises error)."""

    if not tokens or tokens[-1] != '$':
        tokens = tokens + ['$']

    stack = []
    nodestack = []

    # root of the tree
    root = Node(START_SYMBOL)

    stack.append(START_SYMBOL)
    nodestack.append(root)

    idx = 0

    while stack:
        top = stack.pop()
        node = nodestack.pop()
        lookahead = tokens[idx]

        # terminal
        if top in TERMINALS or top == '$':
            if top == lookahead:
                node.name = top
                idx += 1
                continue
            else:
                raise ValueError(f"Tree Build Error: expected {top}, got {lookahead}")

        # nonterminal
        rule = PARSE_TABLE[top].get(lookahead)
        if rule is None:
            raise ValueError(
                f"Tree Build Error: No rule for {top} with lookahead {lookahead}"
            )

        if rule == ['ε']:
            Node("ε", parent=node)
            continue

        # push children in reverse
        for sym in reversed(rule):
            stack.append(sym)
            child = Node(sym, parent=node)
            nodestack.append(child)

    return root


def show_tree(root):
    """Displays parse tree using anytree."""
    print("\n=== Parse Tree ===")
    for pre, fill, node in RenderTree(root):
        print(f"{pre}{node.name}")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    tokens_good = ['{', 'x', ';', 'x', ';', '}', '$']
    tokens_bad = ['{', 'x', 'x', ';', '}', '$']

    print("=== Legitimate test (LL(1) steps) ===")
    print(parse_ll1(tokens_good, verbose=True))

    print("\n=== Legitimate test (Parse Tree) ===")
    tree = build_tree(tokens_good)
    show_tree(tree)

    print("\n=== Illegitimate test (LL(1) steps) ===")
    print(parse_ll1(tokens_bad, verbose=True))

    print("\n=== Illegitimate test (Parse Tree) ===")
    try:
        tree = build_tree(tokens_bad)
        show_tree(tree)
    except Exception as e:
        print(e)