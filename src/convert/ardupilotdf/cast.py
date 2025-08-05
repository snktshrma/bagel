"""Utilities for casting ArduPilot DataFlash schemas to PyArrow types."""

import pyarrow as pa
import yaml

# Mapping from ArduPilot DataFlash ``FMT`` format characters to PyArrow types.
_FORMAT_TO_PA: dict[str, pa.DataType] = {
    "a": pa.string(),  # 64 byte char array
    "b": pa.int8(),
    "B": pa.uint8(),
    "h": pa.int16(),
    "H": pa.uint16(),
    "i": pa.int32(),
    "I": pa.uint32(),
    "q": pa.int64(),
    "Q": pa.uint64(),
    "f": pa.float32(),
    "d": pa.float64(),
    "n": pa.string(),  # 4 char string
    "N": pa.string(),  # 16 char string
    "Z": pa.string(),  # 64 char string
    "c": pa.float32(),  # scaled integers
    "C": pa.float32(),
    "e": pa.float32(),
    "E": pa.float64(),
    "L": pa.float64(),
    "M": pa.int8(),
}


def to_pa_struct(yaml_string: str) -> pa.StructType:
    """Convert a YAML schema string into a :class:`pyarrow.StructType`.

    The YAML string is expected to represent a mapping of field names to
    ArduPilot DataFlash ``FMT`` format characters. For example::

        TimeUS: "Q"
        Roll: "f"

    """
    schema_dict = yaml.safe_load(yaml_string) or {}
    fields = []
    for name, fmt in schema_dict.items():
        try:
            pa_type = _FORMAT_TO_PA[fmt]
        except KeyError as err:  # pragma: no cover - sanity check
            raise ValueError(f"Unsupported DataFlash field format: {fmt}") from err
        fields.append(pa.field(name, pa_type))
    return pa.struct(fields)
