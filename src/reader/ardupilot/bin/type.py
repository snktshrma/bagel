"""Read messages from an ArduPilot DataFlash .bin file by type."""

from collections.abc import Iterator

import pyarrow as pa

from src.convert.converter import MessageConverter
from src.reader.ardupilot.bin.reader import DataFlashReader
from src.reader.type import TypeMessageReader


class TypeMessageReader(TypeMessageReader, DataFlashReader):
    """Read messages from an ArduPilot DataFlash .bin file by type."""

    def _iter_record_batches(  # noqa: PLR0913
        self,
        type_names: list[str],
        start_seconds: float | None,
        end_seconds: float | None,
        ffill: bool,
        schema: pa.Schema,
        converters: dict[str, MessageConverter],
    ) -> Iterator[pa.RecordBatch]:
        """Iterate over record batches for the specified types and time range."""
        raise NotImplementedError("TypeMessageReader for DataFlash logs is not implemented yet")
