"""Bot entry point for the Pipecat development runner.

This module is the main entry point that the Pipecat development runner
calls for each client WebRTC connection. It validates runner arguments,
creates the SmallWebRTCTransport, and delegates to the pipeline builder.
"""

import logging

from pipecat.runner.types import RunnerArguments, SmallWebRTCRunnerArguments
from pipecat.transports.base_transport import TransportParams
from pipecat.transports.network.small_webrtc import SmallWebRTCTransport

from pipeline import run_bot

logger = logging.getLogger(__name__)


async def bot(runner_args: RunnerArguments):
    """Entry point called by the Pipecat runner for each client connection.

    Validates that runner_args is a SmallWebRTCRunnerArguments instance,
    creates a SmallWebRTCTransport with bidirectional audio enabled,
    and starts the voice pipeline.
    """
    if not isinstance(runner_args, SmallWebRTCRunnerArguments):
        logger.error(f"Unsupported runner arguments: {type(runner_args)}")
        return

    transport = SmallWebRTCTransport(
        params=TransportParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
        ),
        webrtc_connection=runner_args.webrtc_connection,
    )
    await run_bot(transport)


if __name__ == "__main__":
    from pipecat.runner.run import main

    main()
