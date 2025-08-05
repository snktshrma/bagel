"""Base classes for ArduPilot DataFlash .bin readers."""

import pathlib
from collections.abc import Iterator
from typing import Any

from src.reader import reader


class DataFlashReader(reader.Reader):
    """Base class for ArduPilot DataFlash ``.bin`` and text logs."""

    def __init__(self, robolog_path: str | pathlib.Path, use_cache: bool = True) -> None:
        """Initialize the DataFlashReader and preload basic metadata."""
        super().__init__(robolog_path, use_cache)

        try:
            from pymavlink import dfreader
        except ImportError as err:  # pragma: no cover - import guard
            raise ImportError(
                "pymavlink is required to read ArduPilot DataFlash logs."
                " Install with 'uv sync --group ardupilot'."
            ) from err

        self._dfreader = dfreader
        filename = str(self.path)
        self._log = (
            dfreader.DFReader_text(filename)
            if dfreader.DFReader_is_text_log(filename)
            else dfreader.DFReader_binary(filename)
        )

        self._message_counts: dict[str, int] = {}
        self._start_seconds: float | None = None
        self._end_seconds: float | None = None

        # Iterate through the log once to gather metadata and counts
        while True:
            msg = self._log.recv_msg()
            if msg is None:
                break
            mtype = msg.get_type()
            self._message_counts[mtype] = self._message_counts.get(mtype, 0) + 1

            timestamp = getattr(msg, "TimeUS", None)
            if timestamp is not None:
                timestamp = timestamp / 1_000_000.0
            else:
                ts_ms = getattr(msg, "TimeMS", None)
                timestamp = ts_ms / 1_000.0 if ts_ms is not None else None

            if timestamp is not None:
                if self._start_seconds is None or timestamp < self._start_seconds:
                    self._start_seconds = timestamp
                if self._end_seconds is None or timestamp > self._end_seconds:
                    self._end_seconds = timestamp

        # Prepare for future iterations
        self._log.rewind()

        self._topics = sorted(self._message_counts.keys())
        self._type_names_map = {topic: topic for topic in self._topics}

    @property
    def metadata(self) -> dict[str, Any]:
        """Return robolog metadata as a JSON-serializable dictionary."""
        return {
            "start_seconds": self.start_seconds,
            "end_seconds": self.end_seconds,
            "message_counts": self._message_counts,
            "size_bytes": self.size_bytes,
        }

    @property
    def start_seconds(self) -> float:
        """Return robolog start time in seconds."""
        return self._start_seconds or 0.0

    @property
    def end_seconds(self) -> float:
        """Return robolog end time in seconds."""
        return self._end_seconds or 0.0

    @property
    def size_bytes(self) -> int:
        """Return robolog size in bytes."""
        return self.path.stat().st_size

    @property
    def topics(self) -> list[str]:
        """Return a list of topics in the robolog."""
        return self._topics

    @property
    def type_names(self) -> dict[str, str]:
        """Return a mapping of topic names to their message type names."""
        return self._type_names_map

    @property
    def message_counts(self) -> dict[str, int]:
        """Return a mapping of topic names to their message counts."""
        return self._message_counts

    @property
    def logging_messages(self) -> Iterator[reader.LoggingMessage]:
        """Iterate over logging messages in the robolog."""
        for ts, _topic, data in self._iter_messages(["MSG"], None, None, False):
            if data is None:
                continue
            yield reader.LoggingMessage(
                robolog_id=self.robolog_id,
                timestamp_seconds=ts,
                level="INFO",
                message=data.get("Message", ""),
            )

    def _iter_messages(
        self,
        topics: list[str],
        start_seconds: float | None,
        end_seconds: float | None,
        timestamps_only: bool,
    ) -> Iterator[tuple[float, str, dict[str, Any] | None]]:
        """Iterate over messages for the specified topics and time range."""
        self._log.rewind()
        while True:
            msg = self._log.recv_msg()
            if msg is None:
                break
            mtype = msg.get_type()
            if mtype not in topics:
                continue

            timestamp = getattr(msg, "TimeUS", None)
            if timestamp is not None:
                timestamp = timestamp / 1_000_000.0
            else:
                ts_ms = getattr(msg, "TimeMS", None)
                timestamp = ts_ms / 1_000.0 if ts_ms is not None else None
            if timestamp is None:
                continue
            if start_seconds is not None and timestamp < start_seconds:
                continue
            if end_seconds is not None and timestamp > end_seconds:
                continue

            data = None if timestamps_only else msg.to_dict()
            yield timestamp, mtype, data
