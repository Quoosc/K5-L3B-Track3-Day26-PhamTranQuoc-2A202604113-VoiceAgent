# Báo cáo nộp bài

## Người nộp

- Phạm Trấn Quốc · 2A202604113 · L3B · bài cá nhân.
- Domain: **Bạn học Git** — trợ lý giọng nói tiếng Việt hướng dẫn các thao tác Git cơ bản cho người mới.
- Đã nộp link repo lên LMS.

## Video demo

[Xem video demo Google Drive](https://drive.google.com/file/d/1P5nWeNbXj28J6w3ktUKD3W-R31jSXR3X/view)

Video dài 1:19, quay màn hình Chrome Pipecat Playground trên cấu hình chốt (VAD 0.60 s, chờ transcript thêm 0.55 s, giới hạn 300 token), phiên `7a0b440d`. Quyền chia sẻ đã đặt *Bất kỳ ai có đường liên kết đều xem được* và đã kiểm tra mở lại bằng cửa sổ ẩn danh.

| Mốc trong video | Tình huống |
| --- | --- |
| 0:30 | Trả lời đúng theo FAQ câu hỏi xem phần đã stage (`git diff --staged`). |
| 0:43 | Từ chối lịch sự câu hỏi ngoài phạm vi về cách nấu canh chua. |
| 0:58 | Ngắt lời khi bot đang trả lời về commit bằng câu hỏi liệt kê nhánh; bot dừng phản hồi cũ và trả lời đúng `git branch` cùng ý nghĩa dấu sao ở khoảng 1:04. |

## Khai báo sử dụng AI

| Công cụ | Công việc hỗ trợ |
| --- | --- |
| OpenAI Codex | Hỗ trợ sinh mã nguồn, soạn nháp FAQ và bộ câu hỏi eval, viết unit test, chỉnh sửa logic chốt lượt STT/grounding và triển khai observer latency theo yêu cầu và kiểm tra của mình. |
| Deepgram Nova-3, Groq (`openai/gpt-oss-120b`), Piper | Các model STT, LLM và TTS chạy trong pipeline của voice agent (và tạo audio mẫu phục vụ kiểm thử lặp lại). |
| Faster Whisper small, Qwen2.5-3B-Instruct, Microsoft Edge TTS | Thử nghiệm đối chiếu cục bộ và kiểm tra thêm nguồn giọng nói trong quá trình chuẩn bị. |

Toàn bộ quá trình chọn domain, thiết kế cấu hình, chạy kiểm thử (`pytest`, `voice-agent eval`, thử nghiệm WebRTC), chọn tham số tuning, quay và kiểm tra video demo đều do mình trực tiếp thực hiện và đối chiếu kết quả.

[Kiến trúc](../ARCHITECTURE.md) · [Đánh giá](../docs/EVALUATION.md)
