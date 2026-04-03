"""Pipeline module for the Voice Agent system.

Constructs and runs the Pipecat voice pipeline with self-hosted
STT, LLM, and TTS services wired together via SmallWebRTCTransport.
"""

import logging

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.audio.vad.vad_analyzer import VADParams
from pipecat.frames.frames import EndFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.processors.aggregators.openai_llm_context import OpenAILLMContext
from pipecat.services.openai.llm import OpenAILLMService
from pipecat.services.openai.stt import OpenAISTTService
from pipecat.services.piper import PiperHttpTTSService
from pipecat.transports.network.small_webrtc import SmallWebRTCTransport

from config import load_config

logger = logging.getLogger(__name__)


async def run_bot(transport: SmallWebRTCTransport):
    """Build and run the voice agent pipeline.

    Initializes STT, LLM, and TTS services from configuration,
    wires them into a Pipecat pipeline with VAD-based interruption,
    and runs the pipeline until the client disconnects.
    """
    config = load_config()

    stt = OpenAISTTService(base_url=config.stt_base_url, api_key=config.stt_api_key)

    llm = OpenAILLMService(
        base_url=config.llm_base_url,
        api_key=config.llm_api_key,
        model=config.llm_model,
    )

    tts = PiperHttpTTSService(
        base_url=config.tts_base_url,
        voice=config.tts_voice,
    )

    context = OpenAILLMContext(
        messages=[{"role": "system", "content": config.system_prompt}]
    )
    context_aggregator = llm.create_context_aggregator(context)

    pipeline = Pipeline(
        [
            transport.input(),
            context_aggregator.user(),
            llm,
            tts,
            transport.output(),
            context_aggregator.assistant(),
        ]
    )

    task = PipelineTask(
        pipeline,
        PipelineParams(
            allow_interruptions=True,
            vad_analyzer=SileroVADAnalyzer(
                params=VADParams(
                    stop_secs=config.vad_stop_secs,
                    confidence=config.vad_confidence,
                )
            ),
        ),
    )

    @transport.event_handler("on_client_connected")
    async def on_connected(transport, webrtc_connection):
        await task.queue_frames([context_aggregator.user().get_context_frame()])

    @transport.event_handler("on_client_disconnected")
    async def on_disconnected(transport, webrtc_connection):
        await task.queue_frames([EndFrame()])

    runner = PipelineRunner()
    await runner.run(task)
