import re
from typing import Literal
from pydantic import BaseModel, Field, model_validator
from typing import Any


def is_camel_case(s: str) -> bool:
    return bool(re.match(r"^[a-z][a-zA-Z0-9]*$", s))

def is_kebab_case(s: str) -> bool:
    return bool(re.match(r"^[a-z]+(-[a-z0-9]+)*$", s))


class OptionSpec(BaseModel):
    value: str = Field(..., min_length=1)
    label: str = Field(..., min_length=1)


class FieldSpec(BaseModel):
    key: str = Field(..., min_length=1)
    type: Literal["text", "number", "select", "date", "checkbox"]
    label: str = Field(..., min_length=1)
    required: bool = False
    placeholder: str | None = None
    options: list[OptionSpec] | None = None

    @model_validator(mode="after")
    def validate_field_logic(self):
        types_with_options = {"select"}
        types_without_options = {"text", "number", "date", "checkbox"}

        if self.type in types_with_options and not self.options:
            raise ValueError(f"Field type '{self.type}' must have non-empty options.")

        if self.type in types_without_options and self.options is not None:
            raise ValueError(f"Field type '{self.type}' must not contain options.")

        if not is_camel_case(self.key):
            raise ValueError(f"Field key '{self.key}' must be in camelCase.")

        return self


class SectionSpec(BaseModel):
    id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    layout: Literal["one-column", "two-column"]
    fields: list[FieldSpec] = Field(..., min_length=1)

    @model_validator(mode="after")
    def validate_section(self):
        if not is_kebab_case(self.id):
            raise ValueError(
                f"Section id '{self.id}' must be in kebab-case (e.g. patient-identity)."
            )
        return self


class JsonSchemaProperty(BaseModel):
    type: Literal["string", "integer", "number", "boolean"]
    description: str | None = None
    minimum: int | float | None = None
    maximum: int | float | None = None
    enum: list[str] | None = None


class JsonSchemaSection(BaseModel):
    schema_: str = Field(
        default="http://json-schema.org/draft-07/schema#",
        alias="$schema"
    )
    title: str
    type: Literal["object"] = "object"
    required: list[str]
    properties: dict[str, JsonSchemaProperty]

    model_config = {"populate_by_name": True}