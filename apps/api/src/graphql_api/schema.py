
import strawberry

from src.graphql_api.resolvers import get_node_by_id, search_nodes
from src.graphql_api.types import EntityNode


@strawberry.type
class Query:
    @strawberry.field
    async def node(self, id: str) -> EntityNode | None:
        """Fetch a single node and its edges by exact ID."""
        return await get_node_by_id(id)

    @strawberry.field
    async def nodes(
        self, label: str | None = None, limit: int = 10
    ) -> list[EntityNode]:
        """Search for nodes optionally filtered by a label."""
        return await search_nodes(label, limit)


schema = strawberry.Schema(query=Query)
