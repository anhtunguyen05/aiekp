from parser_core.factory import ParserFactory
from typescript_extractor.extractor import TypescriptExtractor
from typescript_parser.parser import TypescriptParser


def test_typescript_extractor():
    # 1. Parse using TypescriptParser to get AST
    parser_factory = ParserFactory()
    parser_factory.register_parser(TypescriptParser())
    parser = parser_factory.get_parser(".ts")

    code = b"""
import { Something } from './module';

/** This is a standalone function. */
export function standaloneFunc(a: number, b: number): number {
    return a + b;
}

export const arrowFunc = (x: string) => x;

/** This is a test class. */
export class TestClass extends BaseClass implements ITest {
    
    /** Method one docstring. */
    methodOne(val: any) {
        pass
    }
}

export interface ITest {
    methodOne(val: any): void;
}
"""
    ast = parser.parse(code, "test.ts")

    # 2. Extract using TypescriptExtractor
    extractor = TypescriptExtractor()
    metadata = extractor.extract(ast, "test.ts")

    # 3. Assertions
    assert metadata.file_path == "test.ts"
    assert metadata.language == "typescript"
    assert len(metadata.imports) == 1
    assert metadata.imports[0] == "./module"

    # Check standalone functions
    assert len(metadata.standalone_functions) == 2
    func = metadata.standalone_functions[0]
    assert func.name == "standaloneFunc"
    assert func.docstring == "/** This is a standalone function. */"
    assert func.parameters == ["a: number", "b: number"]
    assert func.return_type == "number"
    assert func.is_exported is True

    arrow_func = metadata.standalone_functions[1]
    assert arrow_func.name == "arrowFunc"
    assert arrow_func.parameters == ["x: string"]
    assert arrow_func.is_exported is True

    # Check classes
    assert len(metadata.classes) == 2
    cls = metadata.classes[0]
    assert cls.name == "TestClass"
    assert cls.docstring == "/** This is a test class. */"
    assert cls.is_exported is True
    assert cls.extends == "BaseClass"
    assert cls.implements == ["ITest"]
    assert cls.is_interface is False

    # Check methods inside class
    assert len(cls.methods) == 1
    method = cls.methods[0]
    assert method.name == "methodOne"
    assert method.docstring == "/** Method one docstring. */"
    assert method.parameters == ["val: any"]
    assert method.return_type is None

    # Check interface
    iface = metadata.classes[1]
    assert iface.name == "ITest"
    assert iface.is_interface is True
    assert iface.is_exported is True
    assert len(iface.methods) == 1
