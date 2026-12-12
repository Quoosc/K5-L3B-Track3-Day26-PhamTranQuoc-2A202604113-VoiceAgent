"""Cấu hình tool theo từng lượt thoại đã chốt."""

import asyncio
import json
from urllib.parse import urlsplit

from openai import APIError, RateLimitError
from pipecat.frames.frames import (
    CancelFrame,
    EndFrame,
    ErrorFrame,
    InterruptionFrame,
    LLMContextFrame,
    LLMTextFrame,
    TTSSpeakFrame,
)
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor
from pipecat.services.llm_service import LLMService

from .config import AgentConfig
from .knowledge import KnowledgeBase, normalize
from .prompts import CLARIFY_REPLY, NOT_FOUND_REPLY, REPEAT_REPLY, faq_operations, social_reply
from .tools import (
    log_voice_lookup,
    resolve_voice_lookup,
    search_knowledge,
    voice_reply,
    voice_topic_schema,
)

TOPIC_INSTRUCTION = (
    "Phân loại nguyên văn câu hỏi vào một trong những tiêu đề FAQ được phép. "
    "Đây là transcript tiếng Việt. Bỏ qua từ nhận dạng vô nghĩa nếu các cụm còn lại "
    "xác định được đúng thao tác và điều kiện trong một mục FAQ. "
    "Chọn outside_faq khi FAQ thiếu thao tác, dù cùng chủ đề. "
    "Chọn unclear khi chưa đủ ý để biết thao tác nào."
)


class GroundedTurnProcessor(FrameProcessor):
    """Buộc lượt nội dung đi qua FAQ, giữ giao tiếp xã giao tự nhiên."""

    def __init__(self, kb: KnowledgeBase, cfg: AgentConfig, llm: LLMService | None = None):
        super().__init__()
        self._kb = kb
        self._cfg = cfg
        self._llm = llm
        self._pending_question = None
        self._retry_task = None
        self._can_retry_topic = (
            urlsplit(cfg.llm_base_url).hostname == "api.groq.com"
            and cfg.model_for("llm") in {"openai/gpt-oss-120b", "openai/gpt-oss-20b"}
        )

    async def _cancel_retry(self):
        self._pending_question = None
        if self._retry_task is not None:
            await self.cancel_task(self._retry_task)
            self._retry_task = None

    async def cleanup(self):
        await self._cancel_retry()
        await super().cleanup()

    async def _speak_routing_error(self, *, rate_limited: bool = False):
        reason = "rate_limit" if rate_limited else "routing_error"
        log_voice_lookup({"found": False, "reason": reason, "results": []},
                         route="fallback")
        answer = (
            "Mình chưa xác minh được hướng dẫn cho yêu cầu này trong tài liệu."
            if self._cfg.language == "vi"
            else "I couldn't verify instructions for that request in the FAQ."
        )
        if rate_limited:
            answer = (
                "Dịch vụ tra cứu đang chạm hạn mức. Bạn thử lại sau nhé."
                if self._cfg.language == "vi"
                else "The lookup service has reached its limit. Please try again later."
            )
        await self.push_frame(TTSSpeakFrame(answer), FrameDirection.DOWNSTREAM)

    async def _retry_topic(self, question: str):
        context = LLMContext(messages=[{"role": "user", "content": question}])
        schema = {
            "type": "object",
            "properties": {"topic": voice_topic_schema(self._kb)},
            "required": ["topic"],
            "additionalProperties": False,
        }
        instruction = f"{TOPIC_INSTRUCTION}\nCụm từ trong FAQ:\n{faq_operations(self._kb)}"
        try:
            reply = await asyncio.wait_for(
                self._llm.run_inference(
                    context, max_tokens=512,
                    system_instruction=instruction,
                    response_schema=schema,
                ),
                timeout=6,
            )
            topic = json.loads(reply or "{}")["topic"]
        except RateLimitError:
            await self._speak_routing_error(rate_limited=True)
            return
        except (APIError, TimeoutError, ValueError, TypeError, KeyError):
            await self._speak_routing_error()
            return
        result = resolve_voice_lookup(self._kb, self._cfg, question, topic)
        log_voice_lookup(result, route="structured_fallback")
        await self.push_frame(TTSSpeakFrame(voice_reply(self._cfg, result)),
                              FrameDirection.DOWNSTREAM)

    async def process_frame(self, frame, direction: FrameDirection):
        await super().process_frame(frame, direction)
        if isinstance(frame, (InterruptionFrame, CancelFrame, EndFrame)):
            await self._cancel_retry()
        if (
            direction is FrameDirection.UPSTREAM
            and isinstance(frame, ErrorFrame)
            and self._llm is not None
            and frame.processor is self._llm
            and self._pending_question is not None
        ):
            question = self._pending_question
            self._pending_question = None
            detail = frame.error.lower()
            if "429" in detail or "rate limit" in detail or "rate_limit" in detail:
                await self._speak_routing_error(rate_limited=True)
            elif self._can_retry_topic and (
                "tool call" in detail or "did not call a tool" in detail
            ):
                self._retry_task = self.create_task(self._retry_topic(question))
            else:
                await self._speak_routing_error()
        if direction is FrameDirection.DOWNSTREAM and isinstance(frame, LLMContextFrame):
            await self._cancel_retry()
            messages = frame.context.get_messages()
            last = messages[-1] if messages else {}
            repeat = REPEAT_REPLY.get(self._cfg.language, REPEAT_REPLY["en"])
            if last == {"role": "developer", "content": repeat}:
                await self.push_frame(TTSSpeakFrame(repeat), direction)
                return
            question = None
            if isinstance(last, dict) and last.get("role") == "user":
                question = last.get("content")
            if isinstance(question, str) and question.strip():
                answer = social_reply(self._cfg, question)
                if answer is None:
                    result = search_knowledge(self._kb, self._cfg, question)
                    if not result["found"]:
                        result["reason"] = "no_candidate"
                        log_voice_lookup(result, route="local")
                        replies = (
                            CLARIFY_REPLY
                            if len(normalize(question).split()) < 4
                            else NOT_FOUND_REPLY
                        )
                        answer = replies.get(self._cfg.language, replies["en"])
                if answer is not None:
                    await self.push_frame(TTSSpeakFrame(answer), direction)
                    return
                frame.context.set_tool_choice("required")
                self._pending_question = question
        await self.push_frame(frame, direction)


class GroundedSpeechProcessor(FrameProcessor):
    """Tool và bộ định tuyến phát bằng TTSSpeakFrame. Chặn chữ sinh trực tiếp từ LLM."""

    async def process_frame(self, frame, direction: FrameDirection):
        await super().process_frame(frame, direction)
        if direction is not FrameDirection.DOWNSTREAM or not isinstance(frame, LLMTextFrame):
            await self.push_frame(frame, direction)
