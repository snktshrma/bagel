"""Read topic frequencies from an ArduPilot DataFlash .bin file."""

from collections.abc import Iterator

import pyarrow as pa

from src.reader.ardupilot.bin.reader import DataFlashReader
from src.reader.frequency import TopicFrequencyReader


class TopicFrequencyReader(TopicFrequencyReader, DataFlashReader):
    """Read topic frequencies from an ArduPilot DataFlash .bin file."""

    def _iter_record_batches(
        self,
        topics: list[str],
        start_seconds: float | None,
        end_seconds: float | None,
        schema: pa.Schema,
    ) -> Iterator[pa.RecordBatch]:
        """Iterate over record batches of topic frequencies."""
        raise NotImplementedError("TopicFrequencyReader for DataFlash logs is not implemented yet")
