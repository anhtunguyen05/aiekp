from metadata_extractor.interfaces import LanguageExtractor
from metadata_extractor.models import ClassMetadata, FileMetadata, FunctionMetadata
from parser_core.models import AiekpAstNode


class TypescriptExtractor(LanguageExtractor):
    """
    Extracts metadata from a Typescript/Javascript AST.
    """

    def extract(self, ast_root: AiekpAstNode, file_path: str) -> FileMetadata:
        classes = []
        standalone_functions = []
        imports = []
        visited = set()

        # Recursively search for classes, functions, imports
        self._find_declarations(
            ast_root, classes, standalone_functions, imports, visited
        )

        return FileMetadata(
            file_path=file_path,
            language="typescript",
            classes=classes,
            standalone_functions=standalone_functions,
            imports=imports,
        )

    def _find_declarations(
        self,
        node: AiekpAstNode,
        classes: list,
        functions: list,
        imports: list,
        visited: set,
    ):
        for i, child in enumerate(node.children):
            docstring = None
            if (
                i > 0
                and node.children[i - 1].type == "comment"
                and node.children[i - 1].text.startswith("/**")
            ):
                docstring = node.children[i - 1].text.strip()

            is_exported = False
            decl_node = child

            # Handle export_statement wrapping a declaration
            if child.type == "export_statement":
                is_exported = True
                if child.children and len(child.children) > 1:
                    # Find the actual declaration inside the export statement
                    for sub in child.children:
                        if sub.type in [
                            "class_declaration",
                            "interface_declaration",
                            "function_declaration",
                            "generator_function",
                            "lexical_declaration",
                            "variable_declaration",
                        ]:
                            decl_node = sub
                            break

            if id(decl_node) not in visited:
                visited.add(id(decl_node))
                if decl_node.type == "class_declaration":
                    classes.append(
                        self._extract_class(decl_node, docstring, is_exported)
                    )
                elif decl_node.type == "interface_declaration":
                    classes.append(
                        self._extract_interface(decl_node, docstring, is_exported)
                    )
                elif decl_node.type in ["function_declaration", "generator_function"]:
                    functions.append(
                        self._extract_function(decl_node, docstring, is_exported)
                    )
                elif decl_node.type in ["lexical_declaration", "variable_declaration"]:
                    # Look for arrow functions assigned to variables
                    for var_decl in decl_node.children:
                        if var_decl.type == "variable_declarator":
                            name_node = self._get_child(var_decl, "identifier")
                            arrow_node = self._get_child(var_decl, "arrow_function")
                            if name_node and arrow_node:
                                functions.append(
                                    self._extract_arrow_function(
                                        arrow_node,
                                        name_node.text,
                                        docstring,
                                        is_exported,
                                    )
                                )
                elif decl_node.type == "import_statement":
                    self._extract_import(decl_node, imports)

            # Recurse into children
            self._find_declarations(child, classes, functions, imports, visited)

    def _extract_import(self, node: AiekpAstNode, imports: list):
        source_node = self._get_child(node, "string")
        if source_node:
            imports.append(source_node.text.strip("\"'"))

    def _extract_class(
        self, node: AiekpAstNode, docstring: str | None, is_exported: bool
    ) -> ClassMetadata:
        name = (
            self._get_child_text(node, "type_identifier")
            or self._get_child_text(node, "identifier")
            or "Unknown"
        )
        methods = []
        extends = None
        implements = []

        class_heritage = self._get_child(node, "class_heritage")
        if class_heritage:
            extends_clause = self._get_child(class_heritage, "extends_clause")
            if extends_clause:
                extends = extends_clause.text.replace("extends", "").strip()

            implements_clause = self._get_child(class_heritage, "implements_clause")
            if implements_clause:
                impl_text = implements_clause.text.replace("implements", "").strip()
                implements = [i.strip() for i in impl_text.split(",") if i.strip()]

        class_body = self._get_child(node, "class_body")
        if class_body:
            for i, child in enumerate(class_body.children):
                if child.type == "method_definition":
                    m_doc = None
                    if (
                        i > 0
                        and class_body.children[i - 1].type == "comment"
                        and class_body.children[i - 1].text.startswith("/**")
                    ):
                        m_doc = class_body.children[i - 1].text.strip()
                    methods.append(self._extract_function(child, m_doc, False))

        return ClassMetadata(
            name=name,
            docstring=docstring,
            methods=methods,
            is_exported=is_exported,
            is_interface=False,
            extends=extends,
            implements=implements,
            start_line=node.start_point[0],
            end_line=node.end_point[0],
        )

    def _extract_interface(
        self, node: AiekpAstNode, docstring: str | None, is_exported: bool
    ) -> ClassMetadata:
        name = self._get_child_text(node, "type_identifier") or "Unknown"
        extends = None

        extends_clause = self._get_child(node, "extends_clause")
        if extends_clause:
            extends = extends_clause.text.replace("extends", "").strip()

        methods = []

        interface_body = self._get_child(node, "interface_body")
        if interface_body:
            for i, child in enumerate(interface_body.children):
                if child.type == "method_signature":
                    m_doc = None
                    if (
                        i > 0
                        and interface_body.children[i - 1].type == "comment"
                        and interface_body.children[i - 1].text.startswith("/**")
                    ):
                        m_doc = interface_body.children[i - 1].text.strip()
                    methods.append(self._extract_function(child, m_doc, False))

        return ClassMetadata(
            name=name,
            docstring=docstring,
            methods=methods,
            is_exported=is_exported,
            is_interface=True,
            extends=extends,
            implements=[],
            start_line=node.start_point[0],
            end_line=node.end_point[0],
        )

    def _extract_function(
        self, node: AiekpAstNode, docstring: str | None, is_exported: bool
    ) -> FunctionMetadata:
        if node.type in ["method_definition", "method_signature"]:
            name = self._get_child_text(node, "property_identifier") or "Unknown"
        else:
            name = self._get_child_text(node, "identifier") or "Unknown"

        params_node = self._get_child(node, "formal_parameters")
        params_list = []
        if params_node:
            raw_params = params_node.text.strip("()")
            if raw_params:
                params_list = [p.strip() for p in raw_params.split(",") if p.strip()]

        return_type = None
        type_node = self._get_child(node, "type_annotation")
        if type_node:
            return_type = type_node.text.lstrip(":").strip()

        return FunctionMetadata(
            name=name,
            docstring=docstring,
            parameters=params_list,
            return_type=return_type,
            is_exported=is_exported,
            start_line=node.start_point[0],
            end_line=node.end_point[0],
        )

    def _extract_arrow_function(
        self, node: AiekpAstNode, name: str, docstring: str | None, is_exported: bool
    ) -> FunctionMetadata:
        params_node = self._get_child(node, "formal_parameters")
        params_list = []
        if params_node:
            raw_params = params_node.text.strip("()")
            if raw_params:
                params_list = [p.strip() for p in raw_params.split(",") if p.strip()]
        else:
            identifier = self._get_child(node, "identifier")
            if identifier:
                params_list = [identifier.text]

        return_type = None
        type_node = self._get_child(node, "type_annotation")
        if type_node:
            return_type = type_node.text.lstrip(":").strip()

        return FunctionMetadata(
            name=name,
            docstring=docstring,
            parameters=params_list,
            return_type=return_type,
            is_exported=is_exported,
            start_line=node.start_point[0],
            end_line=node.end_point[0],
        )

    def _get_child(self, node: AiekpAstNode, child_type: str) -> AiekpAstNode | None:
        for child in node.children:
            if child.type == child_type:
                return child
        return None

    def _get_child_text(self, node: AiekpAstNode, child_type: str) -> str | None:
        child = self._get_child(node, child_type)
        return child.text if child else None
