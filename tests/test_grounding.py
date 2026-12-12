import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from pipecat.frames.frames import ErrorFrame, LLMContextFrame, LLMTextFrame, TTSSpeakFrame
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from voice_agent.config import load_config
from voice_agent.grounding import GroundedSpeechProcessor, GroundedTurnProcessor
from voice_agent.knowledge import KnowledgeBase
from voice_agent.tools import OUTSIDE_FAQ, make_knowledge_handler, resolve_voice_lookup

from .conftest import ROOT


async def test_voice_tool_checks_the_final_transcript_and_reads_the_source(base_env):
    cfg = load_config(base_env)
    kb = KnowledgeBase.from_file(ROOT / "knowledge" / "faq.md")
    context = LLMContext(messages=[{
        "role": "user",
        "content": "Em muốn ra phần đã đưa vào stage trước lúc commit dùng lệnh gì?",
    }])
    params = SimpleNamespace(
        context=context,
        arguments={
            "topic": "Xem khác biệt đã stage trước khi lưu?",
            "query": "unstage file before commit git command",
        },
        result_callback=AsyncMock(),
        llm=SimpleNamespace(push_frame=AsyncMock()),
    )

    await make_knowledge_handler(kb, cfg, voice=True)(params)

    result = params.result_callback.await_args.args[0]
    assert result["found"]
    assert result["results"][0]["question"] == "Xem khác biệt đã stage trước khi lưu?"
    assert not params.result_callback.await_args.kwargs["properties"].run_llm
    speech = params.llm.push_frame.await_args.args[0]
    assert isinstance(speech, TTSSpeakFrame)
    assert "git diff --staged" in speech.text
    assert "`" not in speech.text


def test_scope_refusal_is_not_overridden_by_lexical_match(base_env):
    cfg = load_config(base_env)
    kb = KnowledgeBase.from_file(ROOT / "knowledge" / "faq.md")
    question = "Đổi tên một nhánh cục bộ như thế nào?"
    assert kb.search(question, min_score=cfg.kb_min_score)
    assert resolve_voice_lookup(kb, cfg, question, OUTSIDE_FAQ) == {
        "found": False,
        "reason": OUTSIDE_FAQ,
        "results": [],
    }


def test_transcript_resolves_conflicting_variants_of_the_same_command(base_env):
    cfg = load_config(base_env)
    kb = KnowledgeBase.from_file(ROOT / "knowledge" / "faq.md")
    result = resolve_voice_lookup(
        kb,
        cfg,
        "So phần staging với commit hiện tại trước khi lưu",
        "Xem khác biệt của thay đổi chưa stage?",
    )
    assert result["results"][0]["question"] == "Xem khác biệt đã stage trước khi lưu?"
    assert result["reason"] == "same_command_transcript"


@pytest.mark.parametrize(("question", "topic"), [
    ("Em biết git diff --staged rồi. Muốn xem phần chưa stage thì dùng lệnh nào?",
     "Xem khác biệt của thay đổi chưa stage?"),
    ("Em không muốn tạo nhánh mới rồi chuyển sang. Nhánh đã tồn tại, "
     "chỉ cần chuyển sang nhánh đã có sẵn.", "Chuyển sang một nhánh đã có sẵn?"),
    ("Em đã rà phần đã đưa vào staging trước lúc commit, giờ muốn xem riêng những "
     "dòng chưa stage thì dùng lệnh gì?", "Xem khác biệt của thay đổi chưa stage?"),
    ("Ý em không phải tạo nhánh mới. Giờ muốn chuyển sang nhánh đã có sẵn.",
     "Chuyển sang một nhánh đã có sẵn?"),
])
def test_previous_operation_does_not_override_requested_variant(base_env, question, topic):
    kb = KnowledgeBase.from_file(ROOT / "knowledge" / "faq.md")
    result = resolve_voice_lookup(kb, load_config(base_env), question, topic)
    assert result["results"][0]["question"] == topic


async def test_empty_turn_speaks_recovery_without_guessing_transcript(base_env, monkeypatch):
    from voice_agent.prompts import REPEAT_REPLY

    kb = KnowledgeBase.from_file(ROOT / "knowledge" / "faq.md")
    processor = GroundedTurnProcessor(kb, load_config(base_env))
    forward = AsyncMock()
    monkeypatch.setattr(processor, "push_frame", forward)
    context = LLMContext(messages=[{"role": "developer", "content": REPEAT_REPLY["vi"]}])
    await processor.process_frame(LLMContextFrame(context=context), FrameDirection.DOWNSTREAM)
    speech = forward.await_args.args[0]
    assert isinstance(speech, TTSSpeakFrame)
    assert speech.text == REPEAT_REPLY["vi"]


@pytest.mark.parametrize(("question", "choice"), [
    ("Ngày mai có mưa không?", None),
    ("Chào bạn. Xóa nhánh cũ bằng cách nào?", None),
    ("Làm sao đổi tên một nhánh cục bộ?", "required"),
    ("Cảm ơn bạn nhé!", None),
])
async def test_route_requires_semantic_lookup_only_for_candidates(
    base_env, monkeypatch, question, choice,
):
    kb = KnowledgeBase.from_file(ROOT / "knowledge" / "faq.md")
    processor = GroundedTurnProcessor(kb, load_config(base_env))
    forward = AsyncMock()
    monkeypatch.setattr(processor, "push_frame", forward)
    context = LLMContext(messages=[{"role": "user", "content": question}])
    frame = LLMContextFrame(context=context)

    await processor.process_frame(frame, FrameDirection.DOWNSTREAM)

    forward.assert_awaited_once()
    forwarded_frame = forward.await_args.args[0]
    if choice:
        assert context.tool_choice == choice
        assert forwarded_frame is frame
    else:
        assert isinstance(forwarded_frame, TTSSpeakFrame)
        expected = "Không có gì" if question.startswith("Cảm ơn") else "chưa có thông tin"
        assert expected in forwarded_frame.text


async def test_unverified_llm_text_does_not_reach_tts(monkeypatch):
    processor = GroundedSpeechProcessor()
    forward = AsyncMock()
    monkeypatch.setattr(processor, "push_frame", forward)
    await processor.process_frame(LLMTextFrame("Lời đáp chưa kiểm tra"), FrameDirection.DOWNSTREAM)
    forward.assert_not_called()
    speech = TTSSpeakFrame("Lời đáp từ FAQ")
    await processor.process_frame(speech, FrameDirection.DOWNSTREAM)
    forward.assert_awaited_once_with(speech, FrameDirection.DOWNSTREAM)


@pytest.mark.parametrize(("error", "message"), [
    ("Tool choice is required", "chưa xác minh được"),
    ("HTTP 429: rate limit reached", "chạm hạn mức"),
])
async def test_provider_failure_explains_the_error_once(base_env, monkeypatch, error, message):
    kb = KnowledgeBase.from_file(ROOT / "knowledge" / "faq.md")
    llm = FrameProcessor()
    router = GroundedTurnProcessor(kb, load_config(base_env), llm)
    forward = AsyncMock()
    monkeypatch.setattr(router, "push_frame", forward)
    context = LLMContext(messages=[{"role": "user", "content": "Đổi tên nhánh cục bộ thế nào?"}])
    await router.process_frame(LLMContextFrame(context=context), FrameDirection.DOWNSTREAM)
    assert context.tool_choice == "required"
    failure = ErrorFrame(error, processor=llm)
    await router.process_frame(failure, FrameDirection.UPSTREAM)
    await router.process_frame(failure, FrameDirection.UPSTREAM)

    replies = [
        call.args[0] for call in forward.await_args_list if isinstance(call.args[0], TTSSpeakFrame)
    ]
    reply, = replies
    assert message in reply.text


@pytest.mark.parametrize("error", [
    "Tool choice is required, but model did not call a tool",
    "Failed to parse tool call arguments as JSON",
])
@pytest.mark.parametrize("model", ["openai/gpt-oss-120b", "openai/gpt-oss-20b"])
async def test_groq_tool_failure_retries_only_the_topic(base_env, monkeypatch, error, model):
    cfg = load_config({
        **base_env,
        "LLM_BASE_URL": "https://api.groq.com/openai/v1",
        "LLM_MODEL": model,
    })
    kb = KnowledgeBase.from_file(ROOT / "knowledge" / "faq.md")
    llm = SimpleNamespace(run_inference=AsyncMock(return_value='{"topic": "outside_faq"}'))
    router = GroundedTurnProcessor(kb, cfg, llm)
    forward = AsyncMock()
    monkeypatch.setattr(router, "push_frame", forward)
    monkeypatch.setattr(router, "create_task", asyncio.create_task)
    question = "Đổi tên nhánh cục bộ thế nào?"
    context = LLMContext(messages=[{"role": "user", "content": question}])
    await router.process_frame(LLMContextFrame(context=context), FrameDirection.DOWNSTREAM)
    failure = ErrorFrame(error, processor=llm)
    await router.process_frame(failure, FrameDirection.UPSTREAM)
    await router._retry_task

    call = llm.run_inference.await_args
    assert call.args[0].get_messages() == [{"role": "user", "content": question}]
    assert call.kwargs["response_schema"]["additionalProperties"] is False
    speech = forward.await_args.args[0]
    assert isinstance(speech, TTSSpeakFrame)
    assert "chưa có thông tin" in speech.text
