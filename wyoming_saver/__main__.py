"""Entry point for wyoming-saver."""

import argparse
import asyncio
import logging
from functools import partial
from pathlib import Path

from wyoming.info import AsrModel, AsrProgram, Attribution, Info
from wyoming.server import AsyncServer

from . import __version__
from .handler import AudioSaverEventHandler

_LOGGER = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="Wyoming Audio Saver")
    parser.add_argument(
        "--uri",
        default="tcp://0.0.0.0:10601",
        help="URI to bind the server to (default: tcp://0.0.0.0:10601)",
    )
    parser.add_argument(
        "--output-dir",
        default="/data/recordings",
        help="Directory to save WAV files (default: /data/recordings)",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.debug else logging.INFO,
        format="%(asctime)s %(name)s %(levelname)s: %(message)s",
    )

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    _LOGGER.info("Saving recordings to: %s", output_dir)

    wyoming_info = Info(
        asr=[
            AsrProgram(
                name="wyoming-saver",
                attribution=Attribution(
                    name="wyoming-saver",
                    url="https://github.com/",
                ),
                installed=True,
                description="Records incoming audio to WAV files",
                version=__version__,
                models=[
                    AsrModel(
                        name="audio-saver",
                        attribution=Attribution(
                            name="wyoming-saver",
                            url="https://github.com/",
                        ),
                        installed=True,
                        description="Saves audio to disk",
                        version=__version__,
                        languages=["en-GB", "en-US"],
                    )
                ],
            )
        ],
    )

    server = AsyncServer.from_uri(args.uri)
    _LOGGER.info("Starting server on %s", args.uri)

    asyncio.run(
        server.run(
            partial(
                AudioSaverEventHandler,
                wyoming_info,
                output_dir,
            )
        )
    )


if __name__ == "__main__":
    main()
