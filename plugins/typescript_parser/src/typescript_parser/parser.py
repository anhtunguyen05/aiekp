
import tree_sitter_javascript as tsjavascript
import tree_sitter_typescript as tstypescript
from parser_core import AiekpAstNode, LanguageParser
from tree_sitter import Language, Node, Parser


class TypescriptParser(LanguageParser):
    """
    Typescript and Javascript implementation of the LanguageParser using tree-sitter.
    """

    def __init__(self):
        self.ts_language = Language(tstypescript.language_typescript())
        self.tsx_language = Language(tstypescript.language_tsx())
        self.js_language = Language(tsjavascript.language())

        self.ts_parser = Parser(self.ts_language)
        self.tsx_parser = Parser(self.tsx_language)
        self.js_parser = Parser(self.js_language)

    @property
    def supported_extensions(self) -> list[str]:
        return [".ts", ".tsx", ".js", ".jsx"]

    def parse(self, file_content: bytes, file_path: str = "") -> AiekpAstNode:
        """
        Parses TS/JS source code into a normalized AiekpAstNode.
        """
        if file_path.endswith((".tsx", ".jsx")):
            tree = self.tsx_parser.parse(file_content)
        elif file_path.endswith(".ts"):
            tree = self.ts_parser.parse(file_content)
        else:
            tree = self.js_parser.parse(file_content)

        return self._map_node(tree.root_node, file_content)

    def _map_node(self, node: Node, source: bytes) -> AiekpAstNode:
        """
        Recursively maps a tree-sitter Node to an AiekpAstNode.
        """
        try:
            text = source[node.start_byte : node.end_byte].decode(
                "utf-8", errors="replace"
            )
        except Exception:
            text = ""

        children = [self._map_node(child, source) for child in node.children]

        return AiekpAstNode(
            type=node.type,
            text=text,
            start_byte=node.start_byte,
            end_byte=node.end_byte,
            start_point=node.start_point,
            end_point=node.end_point,
            children=children,
            properties={},
        )
