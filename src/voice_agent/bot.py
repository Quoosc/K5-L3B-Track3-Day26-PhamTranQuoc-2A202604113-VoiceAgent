"""Voice agent hỏi đáp — pipeline Pipecat.

    Mic ─► transport.input ─► STT ─► user aggregator ─► LLM (+tool search_knowledge)
         ─► TTS ─► transport.output ─► Loa
                                   └─► assistant aggregator (lưu lịch sử hội thoại)

Chạy:  voice-agent run      (hoặc: python -m voice_agent.bot)
Mở:    http://localhost:7860/client
"""

from __future__ import annotations

import os
import uuid

from loguru import logger
from pipecat.adapters.llm.schemas.tools_schema import ToolsSchema
from pipecat.frames.frames import TTSSpeakFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineParams, PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
    LLMUserAggregatorParams,
)
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.transports.base_transport import BaseTransport, TransportParams
from pipecat.turns.empty_user_turn import EmptyUserTurnConfig
from pipecat.turns.user_mute.always_user_mute_strategy import AlwaysUserMuteStrategy
from pipecat.turns.user_start import TranscriptionUserTurnStartStrategy, VADUserTurnStartStrategy
from pipecat.turns.user_stop.speech_timeout_user_turn_stop_strategy import (
    SpeechTimeoutUserTurnStopStrategy,
)
from pipecat.turns.user_turn_strategies import UserTurnStrategies
from pipecat.workers.runner import WorkerRunner

from .config import AgentConfig, load_config
from .grounding import GroundedSpeechProcessor, GroundedTurnProcessor
from .knowledge import KnowledgeBase
from .latency import TurnLatencyObserver
from .prompts import REPEAT_REPLY, build_system_prompt, social_reply
from .services import build_llm, build_stt, build_tts, build_vad
from .tools import SEARCH_KNOWLEDGE, knowledge_tool_schema, make_knowledge_handler
from .transcript import TranscriptLogger


async def run_bot(transport: BaseTransport, runner_args: RunnerArguments, cfg: AgentConfig):
    session_id = uuid.uuid4().hex[:8]
    transcript = TranscriptLogger(session_id)
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    logger.info("Session {} | KB {} mục | {}", session_id, len(kb), cfg.summary())

    stt = build_stt(cfg)
    llm = build_llm(cfg, build_system_prompt(cfg, kb))
    tts = build_tts(cfg)
    llm.register_function(SEARCH_KNOWLEDGE, make_knowledge_handler(kb, cfg, voice=True))

    context = LLMContext(tools=ToolsSchema(standard_tools=[knowledge_tool_schema(kb)]))
    turn_strategies = None
    repeat = REPEAT_REPLY.get(cfg.language, REPEAT_REPLY["en"])
    if cfg.stt_provider == "deepgram":
        turn_strategies = UserTurnStrategies(
            start=[
                VADUserTurnStartStrategy(), TranscriptionUserTurnStartStrategy(use_interim=False),
            ],
            stop=[SpeechTimeoutUserTurnStopStrategy(user_speech_timeout=0.55)],
        )
    user_aggregator, assistant_aggregator = LLMContextAggregatorPair(
        context,
        user_params=LLMUserAggregatorParams(
            vad_analyzer=build_vad(cfg),
            empty_user_turn=EmptyUserTurnConfig(idle_prompt=repeat, interrupted_prompt=repeat),
            user_turn_strategies=turn_strategies,
            # Không cho chen ngang: tắt mic phía agent trong lúc bot đang nói.
            user_mute_strategies=[] if cfg.allow_interruptions else [AlwaysUserMuteStrategy()],
        ),
    )

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            user_aggregator,
            GroundedTurnProcessor(kb, cfg, llm),
            llm,
            GroundedSpeechProcessor(),
            tts,
            transport.output(),
            assistant_aggregator,
        ]
    )

    worker = PipelineWorker(
        pipeline,
        observers=[TurnLatencyObserver(transcript)],
        # enable_metrics: log TTFB/processing time của STT, LLM, TTS -> dùng cho bảng latency.
        params=PipelineParams(enable_metrics=True, enable_usage_metrics=True),
    )
    runner = WorkerRunner(handle_sigint=runner_args.handle_sigint)
    await runner.add_workers(worker)

    @user_aggregator.event_handler("on_user_turn_stopped")
    async def on_user_turn_stopped(aggregator, strategy, message):
        transcript.write("user", message.content)

    @assistant_aggregator.event_handler("on_assistant_turn_stopped")
    async def on_assistant_turn_stopped(aggregator, message):
        transcript.write("assistant", message.content, interrupted=message.interrupted)

    @worker.rtvi.event_handler("on_client_ready")
    async def on_client_ready(rtvi):
        greeting = cfg.greeting or social_reply(cfg, "xin chào")
        if greeting:
            await worker.queue_frames([TTSSpeakFrame(greeting)])

    @transport.event_handler("on_client_connected")
    async def on_client_connected(transport, client):
        logger.info("Client connected")

    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(transport, client):
        logger.info("Client disconnected — transcript: {}", transcript.path)
        await runner.cancel()

    await runner.run()


async def bot(runner_args: RunnerArguments):
    """Entry point mà Pipecat runner gọi cho mỗi phiên kết nối."""
    cfg = load_config()
    cfg.validate()
    transport_params = {
        "webrtc": lambda: TransportParams(audio_in_enabled=True, audio_out_enabled=True),
    }
    transport = await create_transport(runner_args, transport_params)
    await run_bot(transport, runner_args, cfg)


if __name__ == "__main__":
    # Pipecat runner nạp .env với override=True khi import, làm mất biến đặt trên dòng lệnh
    # (vd: KNOWLEDGE_PATH=... voice-agent run). Khôi phục để biến shell luôn được ưu tiên.
    shell_env = dict(os.environ)
    from pipecat.runner.run import main

    os.environ.update(shell_env)
    main()
