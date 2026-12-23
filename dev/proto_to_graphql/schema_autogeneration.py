import ast

from autogeneration_utils import (
    DUMMY_FIELD,
    INDENT,
    INDENT2,
    SCHEMA_EXTENSION,
    SCHEMA_EXTENSION_MODULE,
    get_descriptor_full_pascal_name,
    get_method_name,
    method_descriptor_to_generated_pb2_file_name,
)
from google.protobuf.descriptor import FieldDescriptor
from string_utils import camel_to_snake, snake_to_pascal

# Mapping from proto descriptor type to the python type of a strawberry field.
PROTO_TO_STRAWBERRY_TYPE = {
    FieldDescriptor.TYPE_BOOL: "bool",
    FieldDescriptor.TYPE_FLOAT: "float",
    FieldDescriptor.TYPE_INT32: "int",
    FieldDescriptor.TYPE_INT64: "LongString",
    FieldDescriptor.TYPE_STRING: "str",
    FieldDescriptor.TYPE_DOUBLE: "float",
    FieldDescriptor.TYPE_UINT32: "int",
    FieldDescriptor.TYPE_UINT64: "LongString",
    FieldDescriptor.TYPE_SINT32: "int",
    FieldDescriptor.TYPE_SINT64: "LongString",
    FieldDescriptor.TYPE_BYTES: "str",
    FieldDescriptor.TYPE_FIXED32: "int",
    FieldDescriptor.TYPE_FIXED64: "LongString",
    FieldDescriptor.TYPE_SFIXED32: "int",
    FieldDescriptor.TYPE_SFIXED64: "LongString",
}

"""
Based on graphql_schema_extensions.py, constructs a map from the name of the
extended class to the name of the extending class.
For example
    class AutogenExtension(OriginalAutogen)
would give us {"OriginalAutogen": "AutogenExtension"}
"""


class ClassInheritanceVisitor(ast.NodeVisitor):
    def __init__(self):
        self.inheritance_map = {}

    def visit_ClassDef(self, node):
        for base in node.bases:
            if isinstance(base, ast.Name):  # Direct superclass
                if base.id in self.inheritance_map:
                    raise Exception(
                        f"{base.id} is being extended more than once in {SCHEMA_EXTENSION}. "
                        + "A GraphQL schema class should not be extended more than once."
                    )
                self.inheritance_map[base.id] = node.name
        self.generic_visit(node)


def get_manual_extensions():
    with open(SCHEMA_EXTENSION) as file:
        file_content = file.read()

    parsed_content = ast.parse(file_content)
    visitor = ClassInheritanceVisitor()
    visitor.visit(parsed_content)

    return visitor.inheritance_map


# The resulting map
EXTENDED_TO_EXTENDING = get_manual_extensions()

"""
Given the GenerateSchemaState, generate the whole schema with Strawberry.
"""


def generate_schema(state):
    schema_builder = ""
    schema_builder += "# GENERATED FILE. PLEASE DON'T MODIFY.\n"
    schema_builder += "# Run uv run ./dev/proto_to_graphql/code_generator.py to regenerate.\n"
    schema_builder += "from enum import Enum\n"
    schema_builder += "from typing import Annotated\n"
    schema_builder += "\n"
    schema_builder += "import strawberry\n"
    schema_builder += "\n"
    schema_builder += "import mlflow\n"
    schema_builder += "from mlflow.server.graphql.graphql_custom_scalars import LongString\n"
    schema_builder += "from mlflow.server.graphql.graphql_errors import ApiError\n"
    schema_builder += (
        "from mlflow.server.graphql.graphql_utils import MiddlewareExtension, input_to_dict\n"
    )
    schema_builder += "from mlflow.utils.proto_json_utils import parse_dict\n"
    schema_builder += "\n"

    for enum in sorted(state.enums, key=lambda item: item.full_name):
        pascal_class_name = snake_to_pascal(get_descriptor_full_pascal_name(enum))
        schema_builder += f"\n@strawberry.enum\nclass {pascal_class_name}(Enum):"
        for value in enum.values:
            # Resolvers return proto messages, so the values must be the proto enum numbers.
            schema_builder += f"""\n{INDENT}{value.name} = {value.number}"""
        schema_builder += "\n\n"

    for type in state.types:
        pascal_class_name = snake_to_pascal(get_descriptor_full_pascal_name(type))
        schema_builder += f"\n@strawberry.type\nclass {pascal_class_name}:"
        for field in type.fields:
            strawberry_type = get_strawberry_type_for_field(field, False)
            schema_builder += f"\n{INDENT}{camel_to_snake(field.name)}: {strawberry_type}"

        if type in state.outputs:
            schema_builder += f"\n{INDENT}apiError: ApiError | None"

        if len(type.fields) == 0:
            schema_builder += f"\n{INDENT}{DUMMY_FIELD}"

        schema_builder += "\n\n"

    for input in state.inputs:
        pascal_class_name = snake_to_pascal(get_descriptor_full_pascal_name(input)) + "Input"
        schema_builder += f"\n@strawberry.input\nclass {pascal_class_name}:"
        for field in input.fields:
            strawberry_type = get_strawberry_type_for_field(field, True)
            schema_builder += f"\n{INDENT}{camel_to_snake(field.name)}: {strawberry_type} = None"
        if len(input.fields) == 0:
            schema_builder += f"\n{INDENT}{DUMMY_FIELD}"

        schema_builder += "\n\n"

    schema_builder += "\n@strawberry.type\nclass QueryType:"

    if len(state.queries) == 0:
        schema_builder += f"\n{INDENT}pass\n"

    for query in sorted(state.queries, key=lambda item: item.name):
        schema_builder += generate_resolver_function(query, "field")

    schema_builder += "\n"
    schema_builder += "\n@strawberry.type\nclass MutationType:"

    if len(state.mutations) == 0:
        schema_builder += f"\n{INDENT}pass\n"

    for mutation in sorted(state.mutations, key=lambda item: item.name):
        schema_builder += generate_resolver_function(mutation, "mutation")

    return schema_builder


def apply_schema_extension(referenced_class_name):
    if referenced_class_name in EXTENDED_TO_EXTENDING:
        # The extension module imports the generated one, so the extending class has to be
        # referenced lazily.
        extending_class_name = EXTENDED_TO_EXTENDING[referenced_class_name]
        return f'Annotated["{extending_class_name}", strawberry.lazy("{SCHEMA_EXTENSION_MODULE}")]'
    else:
        return referenced_class_name


def _is_repeated(field):
    # `FieldDescriptor.label` was removed in protobuf 7; `is_repeated` is missing in 5.x and older.
    try:
        return field.is_repeated
    except AttributeError:
        return field.label == FieldDescriptor.LABEL_REPEATED


def get_strawberry_type_for_field(field, is_input):
    if field.type == FieldDescriptor.TYPE_ENUM:
        referenced_class_name = apply_schema_extension(
            get_descriptor_full_pascal_name(field.enum_type)
        )
    elif field.type in (FieldDescriptor.TYPE_GROUP, FieldDescriptor.TYPE_MESSAGE):
        referenced_class_name = apply_schema_extension(
            get_descriptor_full_pascal_name(field.message_type) + ("Input" if is_input else "")
        )
    else:
        scalar_type = PROTO_TO_STRAWBERRY_TYPE[field.type]
        if _is_repeated(field):
            return f"list[{scalar_type} | None] | None"
        else:
            return f"{scalar_type} | None"

    if _is_repeated(field):
        return f"list[{referenced_class_name}] | None"
    else:
        return f"{referenced_class_name} | None"


def generate_resolver_function(method, operation_type):
    full_method_name = get_method_name(method)
    snake_case_method_name = camel_to_snake(method.name)
    pascal_case_method_name = snake_to_pascal(snake_case_method_name)
    pb2_file_name = method_descriptor_to_generated_pb2_file_name(method)
    input_class_name = get_descriptor_full_pascal_name(method.input_type) + "Input"
    output_class_name = get_descriptor_full_pascal_name(method.output_type)

    function_builder = ""
    # Without `MiddlewareExtension`, the field would not be authorized by the basic-auth app.
    function_builder += (
        f"\n{INDENT}@strawberry.{operation_type}(extensions=[MiddlewareExtension()])"
    )
    function_builder += (
        f"\n{INDENT}def {full_method_name}(self, input: {input_class_name} | None = None)"
        f" -> {output_class_name} | None:"
    )
    function_builder += f"\n{INDENT2}input_dict = input_to_dict(input)"
    function_builder += (
        f"\n{INDENT2}request_message = mlflow.protos.{pb2_file_name}.{pascal_case_method_name}()"
    )
    function_builder += f"\n{INDENT2}parse_dict(input_dict, request_message)"
    function_builder += (
        f"\n{INDENT2}return mlflow.server.handlers.{snake_case_method_name}_impl(request_message)"
    )
    function_builder += "\n"
    return function_builder
