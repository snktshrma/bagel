"""MessageConverter implementation for ArduPilot DataFlash messages."""

from typing import Any

import pyarrow as pa

from src.convert import converter
from src.convert.ardupilotdf import cast


class MessageConverter(converter.MessageConverter):
    """Convert ArduPilot DataFlash messages to JSON-serializable dictionaries."""

    def __init__(self, type_name: str, yaml_string: str) -> None:
        """Initialize a DataFlash MessageConverter.

        Args:
            type_name (str): ArduPilot message type name.
            yaml_string (str): YAML string representing the message schema.

        """
        self._type_name = type_name
        self._raw_schema = yaml_string
        self._pa_struct = cast.to_pa_struct(yaml_string)

    @property
    def type_name(self) -> str:
        """Return the type name of the DataFlash message."""
        return self._type_name

    @property
    def raw_schema(self) -> str | bytes:
        """Return the DataFlash message definition string."""
        return self._raw_schema

    @property
    def pa_struct(self) -> pa.StructType:
        """Return the PyArrow StructType that represents the message schema."""
        return self._pa_struct

    def to_dict(self, message: dict[str, Any]) -> dict[str, Any]:
        """Convert a DataFlash message to a JSON-serializable dictionary.

        The message should already be a dictionary with keys matching the schema.
        """
        return message
