"""Read messages from an ArduPilot DataFlash .bin file by topic."""

from collections.abc import Iterator

import pyarrow as pa

from src.convert.converter import MessageConverter
from src.reader.ardupilot.bin.reader import DataFlashReader
from src.reader.topic import TopicMessageReader


class TopicMessageReader(TopicMessageReader, DataFlashReader):
    """Read messages from an ArduPilot DataFlash .bin file by topic."""

    def _iter_record_batches(  # noqa: PLR0913
        self,
        topics: list[str],
        start_seconds: float | None,
        end_seconds: float | None,
        ffill: bool,
        schema: pa.Schema,
        converters: dict[str, MessageConverter],
    ) -> Iterator[pa.RecordBatch]:
        """Iterate over record batches for the specified topics and time range."""
        raise NotImplementedError("TopicMessageReader for DataFlash logs is not implemented yet")
