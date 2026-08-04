
from pydantic import BaseModel, Field


class FunctionMetadata(BaseModel):
    """Metadata extracted for a function or method."""

    name: str = Field(..., description="Name of the function")
    docstring: str | None = Field(None, description="Docstring of the function")
    parameters: list[str] = Field(
        default_factory=list, description="List of parameter names/signatures"
    )
    return_type: str | None = Field(
        None, description="Return type annotation if any"
    )
    start_line: int = Field(..., description="Starting line number (0-indexed)")
    end_line: int = Field(..., description="Ending line number (0-indexed)")


class ClassMetadata(BaseModel):
    """Metadata extracted for a class."""

    name: str = Field(..., description="Name of the class")
    docstring: str | None = Field(None, description="Docstring of the class")
    methods: list[FunctionMetadata] = Field(
        default_factory=list, description="Methods defined in the class"
    )
    start_line: int = Field(..., description="Starting line number (0-indexed)")
    end_line: int = Field(..., description="Ending line number (0-indexed)")


class FileMetadata(BaseModel):
    """Metadata extracted for an entire source code file."""

    file_path: str = Field(..., description="Path to the source file")
    language: str = Field(..., description="Programming language of the file")
    classes: list[ClassMetadata] = Field(
        default_factory=list, description="Classes defined in the file"
    )
    standalone_functions: list[FunctionMetadata] = Field(
        default_factory=list, description="Functions defined outside any class"
    )
