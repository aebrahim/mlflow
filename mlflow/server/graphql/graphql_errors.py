import strawberry


@strawberry.type
class ErrorDetail:
    # NOTE: This is not an exhaustive list, might need to add more things in the future if needed.
    field: str | None
    message: str | None


@strawberry.type
class ApiError:
    code: str | None
    message: str | None
    help_url: str | None
    trace_id: str | None
    error_details: list[ErrorDetail | None] | None
