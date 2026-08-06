from typescript_parser.parser import TypescriptParser


def test_typescript_parser():
    parser = TypescriptParser()
    assert ".ts" in parser.supported_extensions
    assert ".tsx" in parser.supported_extensions

    code = b"class TestClass { testMethod() {} }"
    ast = parser.parse(code, "test.ts")

    assert ast.type == "program"
    assert len(ast.children) == 1
    assert ast.children[0].type == "class_declaration"

    code_tsx = b"const App = () => <div>Hello</div>;"
    ast_tsx = parser.parse(code_tsx, "app.tsx")
    assert ast_tsx.type == "program"
    assert len(ast_tsx.children) == 1
    assert ast_tsx.children[0].type == "lexical_declaration"
