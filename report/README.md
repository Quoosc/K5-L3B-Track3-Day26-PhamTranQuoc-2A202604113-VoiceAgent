# Báo cáo nộp bài

## Người nộp

- Phạm Trấn Quốc · 2A202604113 · L3B · bài cá nhân.
- Bạn học Git hướng dẫn các thao tác Git cơ bản cho người mới.
- LMS đã nộp theo xác nhận của Phạm Trấn Quốc.

## Video demo

Bản ghi cục bộ `logs/Day26-VoiceAgent-PhamTranQuoc-2A202604113.mp4` dài 1:26,
phiên `50f246e2`. Đây là bản quay Chrome Pipecat Playground, kênh trái là câu hỏi
tổng hợp được đưa vào mic ảo, kênh phải là tiếng Piper nhận qua WebRTC.

| Mốc trong video | Tình huống |
| --- | --- |
| 0:34 | Bot trả lời về lịch sử với `git log --oneline`. |
| 0:46 | Bot từ chối câu hỏi về cách nấu canh chua. |
| 1:02 | Câu hỏi về danh sách nhánh chen vào lời đáp về commit. Bot dừng và trả lời câu mới bằng `git branch` ở khoảng 1:11. |

Upload vào thư mục Drive được chỉ định trả về HTTP 404 cho ID thư mục. Bản ghi
đã kiểm tra được hình và hai kênh tiếng ở máy thử. Đang thiếu link file Drive,
quyền xem công khai và phép thử trong phiên ẩn danh.

## Khai báo sử dụng AI

| Công cụ | Công việc |
| --- | --- |
| OpenAI Codex | Đối chiếu kế hoạch, viết FAQ, bộ eval và code cấu hình provider, bổ sung test hồi quy, chạy WebRTC, tổng hợp kết quả thật từ log, quay màn hình và đóng gói video. |
| Deepgram Nova-3, OpenAI GPT-OSS 120B qua Groq, Piper | STT, gọi tool và tạo lời đáp, tổng hợp tiếng của bot và câu hỏi tiếng Việt đưa vào mic ảo. |
| Faster Whisper small, Qwen2.5-3B-Instruct | Pilot cục bộ. Faster Whisper cũng đối chiếu một đoạn âm thanh đã ghi từ demo. |
| Microsoft Edge TTS | Thử phương án tạo tiếng hỏi khác trong giai đoạn chuẩn bị. Các bộ đo và video dùng câu hỏi tổng hợp bằng Piper. |

[Kiến trúc](../ARCHITECTURE.md) · [Đánh giá](../docs/EVALUATION.md)
