
import strawberry


@strawberry.type
class Property:
    key: str
    value: str


@strawberry.type
class RelationshipEdge:
    type: str
    target_id: str
    source_id: str
    properties: list[Property]


@strawberry.type
class EntityNode:
    id: str
    labels: list[str]
    properties: list[Property]
    outgoing_edges: list[RelationshipEdge]
    incoming_edges: list[RelationshipEdge]
