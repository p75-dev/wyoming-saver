"""Wyoming event handler that saves incoming audio to WAV files."""

import io
import logging
import wave
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from wyoming.audio import AudioChunk, AudioStart, AudioStop
from wyoming.asr import Transcript
from wyoming.event import Event
from wyoming.info import Describe, Info
from wyoming.server import AsyncEventHandler

_LOGGER = logging.getLogger(__name__)


class AudioSaverEventHandler(AsyncEventHandler):
    """Handles incoming ASR audio and saves it to WAV files."""

    def __init__(
        self,
        wyoming_info: Info,
        output_dir: Path,
        *args,
        **kwargs,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.wyoming_info = wyoming_info
        self.wyoming_info_event = wyoming_info.event()
        self.output_dir = output_dir

        # Audio state for current session
        self._audio_rate: int = 16000
        self._audio_width: int = 2
        self._audio_channels: int = 1
        self._audio_buffer: bytes = b""

    async def handle_event(self, event: Event) -> bool:
        if Describe.is_type(event.type):
            await self.write_event(self.wyoming_info_event)
            _LOGGER.debug("Sent info")
            return True

        if AudioStart.is_type(event.type):
            audio_start = AudioStart.from_event(event)
            self._audio_rate = audio_start.rate
            self._audio_width = audio_start.width
            self._audio_channels = audio_start.channels
            self._audio_buffer = b""
            _LOGGER.debug(
                "Audio started: rate=%d, width=%d, channels=%d",
                self._audio_rate,
                self._audio_width,
                self._audio_channels,
            )
            return True

        if AudioChunk.is_type(event.type):
            chunk = AudioChunk.from_event(event)
            self._audio_buffer += chunk.audio
            return True

        if AudioStop.is_type(event.type):
            if self._audio_buffer:
                filepath = self._save_wav()
                _LOGGER.info("Saved audio: %s", filepath)
            else:
                _LOGGER.warning("Received AudioStop with no audio data")

            # Respond with a transcript so the Wyoming client is satisfied
            await self.write_event(Transcript(text="saved").event())
            return True

        return True

    def _save_wav(self) -> Path:
        """Write the buffered PCM audio to a WAV file."""
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        short_id = uuid4().hex[:8]
        filename = f"{timestamp}_{short_id}.wav"
        filepath = self.output_dir / filename

        with io.BytesIO() as buf:
            with wave.open(buf, "wb") as wf:
                wf.setnchannels(self._audio_channels)
                wf.setsampwidth(self._audio_width)
                wf.setframerate(self._audio_rate)
                wf.writeframes(self._audio_buffer)

            filepath.write_bytes(buf.getvalue())

        self._audio_buffer = b""
        return filepath
