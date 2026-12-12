# Báo cáo nộp bài

## Người nộp

- Phạm Trấn Quốc · 2A202604113 · L3B · bài cá nhân.
- Bạn học Git hướng dẫn các thao tác Git cơ bản cho người mới.
- LMS đã nộp theo xác nhận của Phạm Trấn Quốc.

## Video demo

[Xem video demo Google Drive](https://drive.google.com/file/d/1HnxPDDvmb5d7rVGIovvqsOUS2rE5acNL/view)

Video dài 1:26, phiên `50f246e2`. Bản quay Chrome Pipecat Playground có câu hỏi
tổng hợp đưa vào mic ảo ở kênh trái và tiếng Piper nhận qua WebRTC ở kênh phải.

| Mốc trong video | Tình huống |
| --- | --- |
| 0:34 | Bot trả lời về lịch sử với `git log --oneline`. |
| 0:46 | Bot từ chối câu hỏi về cách nấu canh chua. |
| 1:02 | Câu hỏi về danh sách nhánh chen vào lời đáp về commit. Bot dừng và trả lời câu mới bằng `git branch` ở khoảng 1:11. |

Phạm Trấn Quốc đã tải video vào thư mục được chỉ định. File Drive có SHA-256
trùng với MP4 cục bộ. Đã mở link trong phiên Chrome ẩn danh chưa đăng nhập và
xác nhận trình phát Drive giải mã cả khung hình lẫn âm thanh.

## Khai báo sử dụng AI

| Công cụ | Công việc |
| --- | --- |
| OpenAI Codex | Đối chiếu kế hoạch, viết FAQ, bộ eval và code cấu hình provider, bổ sung test hồi quy, chạy WebRTC, tổng hợp kết quả thật từ log, quay màn hình và đóng gói video. Triển khai và đo đối chiếu observer latency của bài C. |
| Deepgram Nova-3, OpenAI GPT-OSS 120B qua Groq, Piper | STT, gọi tool và tạo lời đáp, tổng hợp tiếng của bot và câu hỏi tiếng Việt đưa vào mic ảo. |
| Faster Whisper small, Qwen2.5-3B-Instruct | Pilot cục bộ. Faster Whisper cũng đối chiếu một đoạn âm thanh đã ghi từ demo. |
| Microsoft Edge TTS | Thử phương án tạo tiếng hỏi khác trong giai đoạn chuẩn bị. Các bộ đo và video dùng câu hỏi tổng hợp bằng Piper. |

[Kiến trúc](../ARCHITECTURE.md) · [Đánh giá](../docs/EVALUATION.md)
