from typing import NewType

import strawberry
from graphql.language.ast import IntValueNode, ValueNode

LongString = NewType("LongString", str)


def _parse_literal(node: ValueNode, variables: dict[str, object] | None = None) -> int | None:
    if isinstance(node, IntValueNode):
        return int(node.value)
    return None


SCALAR_MAP = {
    LongString: strawberry.scalar(
        name="LongString",
        description="LongString Scalar type to prevent truncation to max integer in JavaScript.",
        serialize=str,
        parse_value=int,
        parse_literal=_parse_literal,
    ),
}
