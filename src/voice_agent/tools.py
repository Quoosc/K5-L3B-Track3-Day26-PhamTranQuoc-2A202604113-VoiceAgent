"""Tool (function calling) mà LLM được phép gọi.

Logic tool viết thuần Python (``search_knowledge``) để test offline; phần adapter
cho Pipecat (``knowledge_tool_schema`` + ``make_knowledge_handler``) chỉ là lớp mỏng.
"""

from __future__ import annotations

import re
from typing import Any

from loguru import logger

from .config import AgentConfig
from .knowledge import KnowledgeBase, normalize
from .prompts import CLARIFY_REPLY, NOT_FOUND_REPLY

SEARCH_KNOWLEDGE = "search_knowledge"
OUTSIDE_FAQ = "outside_faq"
UNCLEAR = "unclear"


def voice_topic_schema(kb: KnowledgeBase) -> dict[str, Any]:
    return {
        "type": "string",
        "enum": [entry.question for entry in kb.entries] + [OUTSIDE_FAQ, UNCLEAR],
        "description": "Tiêu đề FAQ hỗ trợ đúng thao tác và điều kiện của câu hỏi.",
    }


def search_knowledge(kb: KnowledgeBase, cfg: AgentConfig, query: str) -> dict[str, Any]:
    """Kết quả trả cho LLM. Luôn có ``found``; khi found=false không có dữ liệu để bịa."""
    query = (query or "").strip()
    if not query:
        return {"found": False, "reason": "empty_query", "results": []}
    hits = kb.search(query, top_k=cfg.kb_top_k, min_score=cfg.kb_min_score)
    return {
        "found": bool(hits),
        "query": query,
        "results": [h.as_dict() for h in hits],
    }


def knowledge_tool_schema(kb: KnowledgeBase | None = None):
    from pipecat.adapters.llm.schemas.function_schema import FunctionSchema

    if kb is not None:
        return FunctionSchema(
            name=SEARCH_KNOWLEDGE,
            description=(
                "Kiểm tra nguyên văn lượt vừa nói trong FAQ. "
                "Chọn mục đúng toàn bộ thao tác hoặc chọn outside_faq / unclear."
            ),
            properties={"topic": voice_topic_schema(kb)},
            required=["topic"],
        )

    return FunctionSchema(
        name=SEARCH_KNOWLEDGE,
        description=(
            "Tìm câu trả lời trong tài liệu nội bộ. Gọi tool này cho mọi câu hỏi kiến thức "
            "trước khi trả lời."
        ),
        properties={
            "query": {
                "type": "string",
                "description": "Câu hỏi của người dùng, giữ đủ điều kiện và các từ khóa chính.",
            }
        },
        required=["query"],
    )


def resolve_voice_lookup(kb: KnowledgeBase, cfg: AgentConfig, question: str, topic: str):
    """Xác minh lựa chọn theo chính văn bản STT, giữ quyền từ chối ở bước chọn chủ đề."""
    if topic in (OUTSIDE_FAQ, UNCLEAR):
        return {"found": False, "reason": topic, "results": []}

    selected = next((entry for entry in kb.entries if entry.question == topic), None)
    if selected is None:
        return {"found": False, "reason": "invalid_topic", "results": []}

    # A speaker may mention an earlier command or explicitly exclude an option.
    # Check evidence for the requested operation in the remaining clause.
    transcript = normalize(question)
    focus = transcript
    clauses = re.split(r"\b(?:gio muon|chi can|nhung muon|muon xem)\b", transcript)
    if len(clauses) > 1 and clauses[0].strip() and clauses[-1].strip():
        focus = clauses[-1].strip()
    focus = re.split(r"\bkhong phai\b", focus, maxsplit=1)[0].strip() or focus
    hits = kb.search(focus, top_k=len(kb), min_score=cfg.kb_min_score)
    hit = next((hit for hit in hits if hit.entry.question == topic), None)
    if hits and hits[0] != hit and (hit is None or focus == transcript):
        selected_command = re.search(r"`(git [a-z-]+)\b", selected.answer)
        best_command = re.search(r"`(git [a-z-]+)\b", hits[0].entry.answer)
        if selected_command and best_command and selected_command[1] == best_command[1]:
            return {
                "found": True,
                "reason": "same_command_transcript",
                "results": [hits[0].as_dict()],
            }
    if hit is None:
        return {"found": False, "reason": "no_supporting_match", "results": []}
    return {"found": True, "results": [hit.as_dict()]}


def log_voice_lookup(result: dict[str, Any], *, route: str) -> None:
    best = next(iter(result["results"]), {})
    logger.info(
        "tool={} found={} top_heading={!r} top_score={} reason={} route={}",
        SEARCH_KNOWLEDGE,
        result["found"],
        best.get("question"),
        best.get("score"),
        result.get("reason"),
        route,
    )


def voice_reply(cfg: AgentConfig, result: dict[str, Any]) -> str:
    if result["found"]:
        return result["results"][0]["answer"].replace("`", "")
    replies = CLARIFY_REPLY if result["reason"] == UNCLEAR else NOT_FOUND_REPLY
    return replies.get(cfg.language, replies["en"])


def make_knowledge_handler(kb: KnowledgeBase, cfg: AgentConfig, *, voice: bool = False):
    async def handler(params) -> None:
        if voice:
            messages = params.context.get_messages()
            question = next(
                (
                    msg["content"]
                    for msg in reversed(messages)
                    if isinstance(msg, dict)
                    and msg.get("role") == "user"
                    and isinstance(msg.get("content"), str)
                ),
                "",
            )
            result = resolve_voice_lookup(kb, cfg, question, params.arguments.get("topic", ""))
        else:
            result = search_knowledge(kb, cfg, str(params.arguments.get("query", "")))

        log_voice_lookup(result, route="function")
        if not voice:
            await params.result_callback(result)
            return

        from pipecat.frames.frames import FunctionCallResultProperties, TTSSpeakFrame

        await params.result_callback(result, properties=FunctionCallResultProperties(run_llm=False))
        await params.llm.push_frame(TTSSpeakFrame(voice_reply(cfg, result)))

    return handler
