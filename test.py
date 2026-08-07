from tree_sitter_languages import get_parser

parser = get_parser("typescript")
code = b"export interface ITest { methodOne(val: any): void; }"
tree = parser.parse(code)


def p(n, d):
    print(" " * d + n.type)
    for c in n.children:
        p(c, d + 1)


p(tree.root_node, 0)
