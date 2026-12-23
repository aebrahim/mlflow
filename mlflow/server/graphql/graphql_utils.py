import dataclasses
from enum import Enum
from functools import partial
from typing import Any, Callable

from strawberry.extensions import FieldExtension
from strawberry.types import Info

MIDDLEWARE_CONTEXT_KEY = "middleware"


class MiddlewareExtension(FieldExtension):
    """
    Runs the middleware passed in the execution context around a field's resolver.

    Strawberry has no per-execution middleware, and its schema-level ``resolve`` hook sees the
    arguments before they are converted into input objects. A field extension runs after the
    conversion, so the middleware gets the same input instances the resolver does and can both
    read them by attribute and rewrite them. Each middleware is an object with a
    ``resolve(next, root, info, **args)`` method, where ``info`` is the graphql-core resolve info.

    Every field that has a resolver must carry this extension: the authorization middleware of
    the basic-auth app is only applied through it.
    """

    def resolve(self, next_: Callable[..., Any], source: Any, info: Info, **kwargs: Any) -> Any:
        def resolve_field(root: Any, _raw_info: Any, **args: Any) -> Any:
            return next_(root, info, **args)

        for middleware in reversed(info.context.get(MIDDLEWARE_CONTEXT_KEY) or []):
            resolve_field = partial(middleware.resolve, resolve_field)
        return resolve_field(source, info._raw_info, **kwargs)


def _to_proto_json(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.name
    if isinstance(value, list):
        return [_to_proto_json(v) for v in value]
    if dataclasses.is_dataclass(value):
        return input_to_dict(value)
    return value


def input_to_dict(input: Any) -> dict[str, Any]:
    """
    Converts a GraphQL input object into a dictionary that can be parsed into a proto message.
    """
    return {key: _to_proto_json(value) for key, value in vars(input).items()}


def default_resolver(root: Any, name: str) -> Any:
    # Resolvers return proto messages, which do not have every field of the GraphQL type that
    # represents them (e.g. `apiError`).
    return getattr(root, name, None)
