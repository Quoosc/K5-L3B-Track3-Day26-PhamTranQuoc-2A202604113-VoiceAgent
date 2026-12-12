"""System prompt cho voice agent hỏi đáp.

Nguyên tắc cho voice: câu trả lời sẽ được ĐỌC thành tiếng, nên cấm markdown, emoji,
bảng, danh sách dài; câu ngắn; số đọc được.
"""

from __future__ import annotations

import re

from .config import AgentConfig
from .knowledge import KnowledgeBase, normalize

LANGUAGE_NAMES = {"vi": "tiếng Việt", "en": "English"}

NOT_FOUND_REPLY = {
    "vi": "Xin lỗi, mình chưa có thông tin này trong tài liệu.",
    "en": "Sorry, I don't have that information in my documents.",
}

CLARIFY_REPLY = {
    "vi": "Bạn muốn thực hiện thao tác nào? Bạn nói rõ thêm giúp mình nhé.",
    "en": "Which operation would you like to perform?",
}

REPEAT_REPLY = {
    "vi": "Mình chưa nghe rõ. Bạn nói lại giúp mình nhé.",
    "en": "I didn't catch that. Could you repeat it?",
}


def social_reply(cfg: AgentConfig, question: str) -> str | None:
    normalized = normalize(question)
    tail = r"(?: nhe| nha| a| ban oi)?"
    vi = cfg.language == "vi"
    if re.fullmatch(r"(?:(?:xin )?chao(?: ban| moi nguoi)?|hello|hi|alo)" + tail, normalized):
        return f"Xin chào, mình là {cfg.agent_name}." if vi else f"Hi, I'm {cfg.agent_name}."
    if re.fullmatch(r"(?:(?:xin )?cam on(?: ban)?|thank you|thanks)" + tail, normalized):
        return "Không có gì, bạn cứ hỏi thêm nhé." if vi else "You're welcome."
    if re.fullmatch(r"(?:tam biet(?: ban)?|bye|goodbye)" + tail, normalized):
        return "Chào bạn và hẹn gặp lại." if vi else "Goodbye!"
    return None


def faq_operations(kb: KnowledgeBase) -> str:
    return "\n".join(
        f"{entry.question} {entry.aliases[0]}" for entry in kb.entries if entry.aliases
    )


def build_system_prompt(cfg: AgentConfig, kb: KnowledgeBase | None = None) -> str:
    language = LANGUAGE_NAMES.get(cfg.language, cfg.language)
    persona = f"\n{cfg.persona}" if cfg.persona else ""
    operations = f"\nCách diễn đạt tương đương trong FAQ:\n{faq_operations(kb)}" if kb else ""
    return f"""Bạn là {cfg.agent_name}, một voice agent hỏi đáp.{persona}

Quy tắc trả lời:
1. Luôn trả lời bằng {language}.
2. Câu trả lời sẽ được chuyển thành giọng nói: không dùng markdown, emoji, ký hiệu đặc biệt,
   bảng hay gạch đầu dòng. Đọc tên lệnh bằng văn bản thường. Tối đa 2 câu ngắn.
3. Với yêu cầu nội dung, chỉ xuất một lần gọi search_knowledge. Không tự viết câu trả lời,
   kể cả lời từ chối. Chọn mục mô tả đúng thao tác được hỏi.
   So khớp ý nghĩa cả câu và các điều kiện như thay đổi đã stage hay chưa stage.
   Không chuyển câu hỏi sang tiếng khác. Không tìm hướng dẫn cho một thao tác khác.
4. Chọn outside_faq khi thao tác hoặc thông tin không có trong danh sách. Mục trùng chủ đề
   nhưng khác thao tác cũng nằm ngoài FAQ. Khi giọng nói có từ sai, xét phần yêu cầu còn rõ.
   Chọn unclear chỉ khi chưa nhận ra yêu cầu hoặc còn nhiều cách hiểu về thao tác.
   Tool chịu trách nhiệm phát nội dung FAQ, lời từ chối hoặc câu hỏi làm rõ.{operations}"""
