# Báo cáo nộp bài

## Người nộp

- Phạm Trấn Quốc · 2A202604113 · L3B · bài cá nhân.
- Bạn học Git hướng dẫn các thao tác Git cơ bản cho người mới.
- LMS đã nộp theo xác nhận của Phạm Trấn Quốc.

## Video demo

[Xem video demo Google Drive](https://drive.google.com/file/d/1P5nWeNbXj28J6w3ktUKD3W-R31jSXR3X/view)

Video dài 1:19, phiên `7a0b440d`, dùng VAD 0.60 s, chờ transcript thêm
0.55 s và giới hạn 300 token. Bản quay Chrome Pipecat Playground có câu hỏi
tổng hợp đưa vào mic ảo ở kênh trái và tiếng Piper nhận qua WebRTC ở kênh phải.

| Mốc trong video | Tình huống |
| --- | --- |
| 0:30 | Bot trả lời câu xem phần đã stage theo FAQ với `git diff --staged`. |
| 0:43 | Bot từ chối câu hỏi về cách nấu canh chua. |
| 0:58 | Câu hỏi về danh sách nhánh chen vào lời đáp về commit. Bot dừng và trả lời câu mới bằng `git branch` cùng ý nghĩa dấu sao ở khoảng 1:04. |

Video nằm trong thư mục Drive của bài, quyền “Bất kỳ ai có đường liên kết —
Người xem”. Log phiên ghi Silero phát hiện người dùng chen ngang lúc
19:44:56.818 và transport dừng lời đáp cũ sau 12 ms. Trong video, hai
kênh audio ghi khoảng chồng tiếng ở đầu câu hỏi mới.

Đã mở link từ báo cáo bằng Chrome chưa đăng nhập và xác nhận cả hình lẫn
tiếng tại 0:30, 0:44, 0:58 và 1:04. SHA-256 của file Drive trùng với bản
MP4 cục bộ.

## Khai báo sử dụng AI

| Công cụ | Công việc |
| --- | --- |
| OpenAI Codex | Đối chiếu kế hoạch, viết FAQ và bộ eval, cấu hình provider, sửa chốt lượt STT và grounding, bổ sung test hồi quy, phát lại WAV qua WebRTC, tổng hợp log, quay và kiểm tra video. Triển khai và đối chiếu observer latency của bài C. |
| Deepgram Nova-3, OpenAI GPT-OSS 120B qua Groq, Piper | Nhận dạng tiếng Việt, chọn mục FAQ qua tool, tổng hợp lời đáp và câu hỏi đưa vào mic ảo. |
| Faster Whisper small, Qwen2.5-3B-Instruct | Pilot cục bộ. Faster Whisper cũng đối chiếu một đoạn âm thanh đã ghi từ demo. |
| Microsoft Edge TTS | Thử nguồn giọng khác trong giai đoạn chuẩn bị và một lượt cảm ơn bổ sung. Bộ 20 câu, nhóm 5 câu kiểm chứng, tuning và video dùng tiếng hỏi tổng hợp bằng Piper. |

[Kiến trúc](../ARCHITECTURE.md) · [Đánh giá](../docs/EVALUATION.md)
