# Kiến trúc Bạn học Git

## 1. Tổng quan

Bạn học Git là trợ lý giọng nói tiếng Việt cho người mới dùng Git qua dòng lệnh. Phạm vi gồm tạo hoặc sao chép kho, kiểm tra trạng thái tệp, staging, diff, commit, lịch sử, nhánh và remote. FAQ có 15 mục. Những câu như ký GPG, Git LFS và rebase tương tác nằm ngoài tài liệu của trợ lý.

```mermaid
flowchart LR
    Mic["Mic trình duyệt"] --> Transport["SmallWebRTC"]
    Transport --> STT["STT"]
    STT --> Turn["Silero VAD + bộ gom lượt"]
    Turn --> Lookup["Tra FAQ bằng nguyên văn STT"]
    Lookup -->|Có ứng viên| LLM["LLM chọn chủ đề"]
    LLM --> Tool["search_knowledge xác minh chủ đề"]
    LLM -->|Groq GPT-OSS không gọi tool| Retry["Chọn lại chủ đề theo schema JSON"]
    Retry --> Tool
    KB["knowledge/faq.md"] --> Lookup
    KB --> Tool
    Lookup -->|Xã giao hoặc không có ứng viên| TTS["TTS"]
    Tool -->|Văn bản được phép phát| TTS
    TTS --> Out["SmallWebRTC → loa"]
    Turn -.-> Log["logs/transcript-*.jsonl"]
    Out --> Assistant["Bộ gom phản hồi"]
    Assistant -.-> Log
```

Audio từ transport đi qua STT đến bộ gom lượt. VAD ở bộ gom phân tích các frame audio và phát sự kiện nói/dừng để STT dạng phân đoạn biết lúc chốt transcript. Bộ gom phản hồi nằm sau transport output. Xem [pipeline](src/voice_agent/bot.py).

Nguồn đối chiếu từng nhóm FAQ

- Kho và trạng thái. [git-init](https://git-scm.com/docs/git-init), [git-clone](https://git-scm.com/docs/git-clone), [git-status](https://git-scm.com/docs/git-status).
- Staging, đối chiếu và lưu. [git-add](https://git-scm.com/docs/git-add), [git-diff](https://git-scm.com/docs/git-diff), [git-commit](https://git-scm.com/docs/git-commit).
- Lịch sử và nhánh. [git-log](https://git-scm.com/docs/git-log), [git-show](https://git-scm.com/docs/git-show), [git-branch](https://git-scm.com/docs/git-branch), [git-switch](https://git-scm.com/docs/git-switch).
- Remote. [git-remote](https://git-scm.com/docs/git-remote), [git-fetch](https://git-scm.com/docs/git-fetch), [git-push](https://git-scm.com/docs/git-push).

## 2. Thành phần và cấu hình

| Thành phần | Provider và model | Tham số chung |
| --- | --- | --- |
| STT | Deepgram Nova-3 streaming | Tiếng Việt, `endpointing=False`, chốt STT theo tín hiệu VAD của Pipecat |
| LLM | Groq `openai/gpt-oss-120b` qua adapter OpenAI | Temperature 0, tối đa 300 token cho lần gọi tool |
| TTS | Piper, giọng Việt `vi_VN-vais1000-medium` | Speed 1.0 |
| VAD | Silero và `SpeechTimeoutUserTurnStopStrategy` cho Deepgram | Confidence 0.7, đợi người nói tiếp thêm 0.55 s sau VAD stop, cho ngắt lời |
| Knowledge base | FAQ Git 15 mục, tra unigram và bigram có trọng số IDF | Top 1, ngưỡng 0.2 |

Deepgram nhận dạng tiếng Việt dạng streaming với gợi ý ngắn `Git LFS,LFS,GPG,staging,commit,repo`. Khi Silero báo dừng, Pipecat yêu cầu Deepgram chốt transcript. Bộ gom dùng khoảng chờ để nhận đoạn cuối và gộp phần nói tiếp. VAD phát hiện người dùng bắt đầu nói, còn transcript cuối có thể mở lượt khi VAD bỏ sót giọng nhỏ. Transcript tạm không mở lượt. Groq chỉ chọn mục FAQ, ngoài phạm vi hoặc cần hỏi lại. Piper đọc đầu ra đã được xác minh trên máy thử. [Deepgram Endpointing](https://developers.deepgram.com/docs/endpointing/), [Deepgram Keyterm Prompting](https://developers.deepgram.com/docs/keyterm), [Groq Tool Use](https://console.groq.com/docs/tool-use/local-tool-calling), [Piper TTS](https://reference-server.pipecat.ai/en/stable/api/pipecat.services.piper.tts.html).

## 3. Grounding và quyền riêng tư

Mỗi lượt có nội dung được tra bằng nguyên văn STT. Bộ tìm kiếm bỏ dấu, tách n-gram và ưu tiên heading cùng cụm từ tương đương trong comment `aliases`. Khi không có ứng viên vượt ngưỡng, chương trình tự phát lời từ chối hoặc hỏi rõ thêm đối với đoạn quá ngắn. Khi có ứng viên, pipeline buộc Groq gọi `search_knowledge` để chọn một tiêu đề hỗ trợ đúng thao tác, hoặc chọn `outside_faq` hay `unclear`. Tool xác minh tiêu đề bằng truy hồi trên nguyên văn STT. Nếu mục được chọn và ứng viên top 1 thuộc cùng một lệnh Git, tool ưu tiên biến thể top 1 theo STT. Lựa chọn ngoài phạm vi vẫn dẫn tới lời từ chối. Piper đọc nội dung của mục FAQ đã xác minh, hoặc lời từ chối hay hỏi lại đã định sẵn. Tầng trước TTS chặn văn bản do LLM tự phát. Chào hỏi, cảm ơn và tạm biệt đơn thuần có câu xã giao riêng.

Lời hướng dẫn chọn mục dùng ví dụ tương đương từ FAQ. Khi Groq GPT-OSS 120B hoặc 20B bỏ gọi tool bắt buộc hoặc trả tham số tool sai định dạng, pipeline thử lại một lần bằng yêu cầu không streaming với schema JSON gồm đúng một chủ đề. Bộ kiểm tra và nguồn câu trả lời vẫn dùng cùng FAQ. Thử lại tối đa 6 giây và bị hủy khi chen ngang hoặc khi phiên kết thúc. Lỗi còn lại phát lời báo chưa xác minh được. [Groq Structured Outputs](https://console.groq.com/docs/structured-outputs).

Mỗi phiên ghi thời điểm, vai trò và nội dung văn bản. Phần trả lời có cờ `interrupted` khi lượt bị cắt. Log chẩn đoán ghi `found`, tiêu đề, điểm, lý do và tuyến xử lý. Tuyến `local` xác nhận đã truy hồi trên máy khi không có ứng viên. `function` xác nhận Groq đã gọi tool, `structured_fallback` ghi kết quả của lượt chọn lại, và `fallback` ghi lỗi chưa xác minh được. Giữ transcript thô, âm thanh và video ngoài Git. Chỉ dùng trích đoạn cần chấm trong tài liệu đánh giá. [Prompt](src/voice_agent/prompts.py), [retrieval](src/voice_agent/knowledge.py), [tool](src/voice_agent/tools.py), [transcript](src/voice_agent/transcript.py).

## 4. Thí nghiệm tuning

### Mốc trước khi sửa hội thoại

Baseline starter dùng OpenAI dừng ở kiểm tra khóa. Phiên cục bộ `6274abd3` kết nối WebRTC và thu được transcript, nhưng đường đáp Qwen chậm và có lượt bị hủy. Bốn cấu hình so sánh tính từ baseline **cloud** với cùng Deepgram, Groq, Piper, FAQ, prompt và phần cứng. Mỗi cấu hình khởi động agent riêng và dùng cùng năm đoạn WAV của câu 1, 4, 8, 11, 20. Câu 11 có khoảng ngập ngừng 0.56 s giữa hai vế.

Nguồn nói là Piper tiếng Việt phát qua Web Audio vào track mic ảo của Chrome. Trình duyệt truyền audio qua SmallWebRTC. Độ trễ tính từ cuối đoạn nói đã cắt im lặng đến cửa sổ audio đầu tiên trên track đáp có RMS trên 0.009. Cả hai mốc dùng đồng hồ `performance.now()` trên cùng trang. Cửa sổ đo 512 mẫu ở 48 kHz. Phép đo gồm buffer giải mã WebRTC ở client và chưa gồm độ trễ loa vật lý. Giọng tổng hợp và mạng trong một buổi đo giới hạn khả năng khái quát.

| Phiên | VAD (s) | Token tối đa | Câu 1 (s) | Câu 4 (s) | Câu 8 (s) | Câu 11 (s) | Câu 20 (s) | TB (s) | Bị cắt hoặc tách | Đúng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `343c012a` | 0.2 | 300 | 1.716 | 3.091 | 2.127 | 4.166 | 2.406 | 2.701 | 3 | 4/5 |
| `84557b6e` | 0.6 | 300 | 2.527 | 3.254 | 2.617 | 2.399 | 2.030 | 2.566 | 1 | 3/5 |
| `55282644` | 1.0 | 300 | 3.680 | 2.881 | 3.228 | 3.203 | 2.059 | 3.010 | 0 | 3/5 |
| `297ffa63` | 0.6 | 600 | 3.598 | 3.041 | 4.532 | 5.527 | 4.056 | 4.151 | 0 | 4/5 |

Tính trung bình bằng năm lượt có audio đáp ở mỗi hàng. Lượt không có audio sẽ mang kết quả sai và bị loại khỏi trung bình latency. Câu trong phạm vi đạt khi có lời đáp đúng thao tác FAQ dù STT sai vài từ. Câu 4 ở 0.2 s được tính đúng nội dung dù bot đáp hai lần. Đếm một lần cắt hoặc tách trên mỗi câu phát nếu transcript bị cụt vế hoặc phát sinh nhiều lượt user. Đây là dấu hiệu ở cấp hội thoại. Lỗi nhận sai từ đơn được ghi riêng.

Ở bản `59cec68`, cấu hình **0.6 s và 600 token** được chọn để đánh giá và quay demo. Ở mốc 300 token, 0.6 s có trung bình thấp nhất và giữ câu ngập ngừng 11 thành một lượt. Cấu hình 0.2 s đúng thêm một câu nhưng tách câu 4 và 11 thành nhiều lượt. Cấu hình 1.0 s giữ trọn mạch câu trong mẫu nhưng chậm hơn 0.445 s so với 0.6 s ở cùng giới hạn 300 token, đồng thời vẫn nghe sai từ ở câu 1 và 4.

Lần chạy đủ 20 câu đầu tiên ở 300 token có một câu từ chối bị cắt. Giữ VAD 0.6 s và nâng giới hạn lên 600 token cho kết quả 4/5 ở lần thử năm câu, trung bình 4.151 s. Phiên 600 token có thời gian chạy chồng với chuẩn bị demo trên máy thử. Chênh lệch thời gian giữa hai phiên còn chịu ảnh hưởng của tải máy và đáp ứng cloud.

### Tuning ở lần sửa đầu

Ba phiên dùng lại năm WAV của câu 1, 6, 10, 11 và 16. Deepgram Nova-3, Groq
`openai/gpt-oss-120b` ở 300 token, Piper, keyterm, ngưỡng FAQ và khoảng đợi
sau VAD stop 0.35 s giống nhau. Tham số thay đổi giữa các phiên là `VAD_STOP_SECS`.

| Phiên | VAD (s) | Câu 1 (s) | Câu 6 (s) | Câu 10 (s) | Câu 11 (s) | Câu 16 (s) | TB (s) | Cắt hoặc tách | Đúng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `eab6e982` | 0.35 | 2.080 | 1.773 | 1.690 | −1.203 | 1.075 | 1.654 (4 lượt) | 1 | 4/5 |
| `4a6e19d1` | 0.60 | 2.400 | 2.159 | 2.032 | 2.133 | 1.407 | 2.026 (5 lượt) | 0 | 5/5 |
| `c1c90d96` | 0.90 | 2.359 | 2.303 | 2.279 | 3.626 | 1.644 | 2.442 (5 lượt) | 0 | 5/5 |

Ở 0.35 s, câu 11 tách thành hai lượt STT và bot phát âm thanh khi WAV vẫn
đang chạy. Số âm được giữ trong bảng và bỏ khỏi trung bình vì lượt đáp bắt đầu
trước mốc cuối câu. Ở 0.60 s, câu 10 thiếu từ cuối “cách nào” nhưng giữ được
cả thao tác liệt kê lẫn xác định nhánh hiện tại, nên không tính mất vế.

Chọn **VAD 0.60 s, 300 token** cho lần phát lại đầu. Mốc này giữ được câu ngập ngừng, cùng đạt
5/5 với 0.90 s và có độ trễ trung bình thấp hơn 0.416 s trong mẫu. Nội dung
đọc bằng Piper giờ lấy từ FAQ hoặc lời từ chối định sẵn. Ngân sách 300 token
dùng để chọn chủ đề. Bảng cũ đo trước khi sửa và dùng nhóm câu khác.

### Tuning trên bản cuối

Mỗi phiên phát cùng năm WAV gốc của câu 2, 3, 4, 11 và 16. Nhóm này
kiểm tra ba lỗi của lần phát lại đầu, câu ngập ngừng và một câu ngoài phạm vi.
Giữ khoảng chờ sau VAD stop 0.55 s, Deepgram Nova-3, GPT-OSS 120B qua Groq
ở 300 token, Piper và ngưỡng truy hồi 0.20. Chỉ đổi `VAD_STOP_SECS`.

| Phiên | VAD (s) | Câu 2 (s) | Câu 3 (s) | Câu 4 (s) | Câu 11 (s) | Câu 16 (s) | TB (s) | Cắt hoặc tách | Đúng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `45fa6250` | 0.35 | 2.868 | 2.345 | 2.097 | 1.916 | 1.361 | 2.117 | 0 | 5/5 |
| `24ef66fc` | 0.60 | 2.546 | 2.459 | 2.448 | 3.437 | 1.628 | 2.504 | 0 | 5/5 |
| `c9bc53ec` | 0.90 | 3.635 | 2.733 | 2.519 | 2.944 | 2.018 | 2.770 | 0 | 5/5 |

Thử riêng một bản sao của WAV câu 11 với khoảng ngập ngừng tăng từ 0.56 s
lên 0.85 s. Phiên 0.35 s `0dc6383b` tách thành hai lượt STT. Phiên 0.60 s
`b42b543b` giữ hai vế trong một lượt và trả lời đúng. Chọn **VAD 0.60 s
và 300 token** vì giữ được câu có khoảng ngập ngừng dài hơn và nhanh hơn
0.266 s so với 0.90 s trong bảng. Ca thử riêng xét số lượt STT, ngoài
mẫu số năm câu và phép đo latency chính.

### Bài nâng cao C — Đo ở server

`TurnLatencyObserver` lấy mốc `UserStoppedSpeakingFrame` khi Pipecat chốt lượt và
mốc `BotStartedSpeakingFrame` đầu tiên do transport phát. Observer đọc lần đẩy
đầu của frame theo hướng downstream, bỏ qua lời chào và xóa mốc đang chờ khi
người dùng bắt đầu lượt mới hoặc có tín hiệu ngắt. Mốc lấy từ đồng hồ pipeline
theo nano giây. Nhật ký JSONL lưu hai mốc và hiệu số tính bằng giây theo cùng ID
phiên. Chỉ số này đo đoạn xử lý sau khi chốt lượt trên server. Phép đo ở bảng
trên còn tính thời gian từ lúc hết âm thanh đầu vào và độ trễ phát trên WebRTC.
Các lượt có audio đáp sau khi ngắt vẫn có thể đo được độ trễ lúc bắt đầu phát.

```powershell
.\.venv\Scripts\voice-agent.exe latency 'logs/transcript-*.jsonl'
```

Lệnh đọc cả đường dẫn và glob, hợp nhất các đường dẫn trùng, in trung bình
và p90 theo hạng gần nhất. Kết quả đo trước/sau khi gắn observer ở
[Đánh giá, mục 5](docs/EVALUATION.md#5-bài-nâng-cao-c--đo-latency-tự-động).
Số đo trên bản nộp ở [Đối chiếu observer trên bản cuối](docs/EVALUATION.md#đối-chiếu-observer-trên-bản-cuối).

## 5. Xử lý tình huống

| Tình huống | Cơ chế |
| --- | --- |
| Ngoài tài liệu | Lượt không có ứng viên hoặc không có mục hướng dẫn đúng thao tác nhận lời từ chối. |
| Câu mơ hồ hoặc STT nghe sai | Agent hỏi rõ khi câu quá ngắn hoặc bước chọn chủ đề trả `unclear`. Xem các lần phát lại WAV gốc ở [đánh giá, mục 6](docs/EVALUATION.md#6-kiểm-chứng-sau-khi-sửa). |
| Ngắt lời | Phiên demo `7a0b440d` nhận câu hỏi danh sách nhánh trong lúc đang phát đáp án về commit, dừng phản hồi cũ rồi trả lời bằng `git branch`. Khi tắt `ALLOW_INTERRUPTIONS`, Pipecat mute lượt người dùng trong lúc bot nói. |
| Provider không sẵn sàng | `check --online` phát hiện baseline thiếu khóa. Bản cloud xác thực được Deepgram và Groq. Khi phiên cục bộ không đáp kịp, tác vụ LLM bị hủy khi bắt đầu lượt mới. Log Pipecat ghi lỗi và chỉ số xử lý. |
| Người dùng im lặng | Agent chờ lượt nói mới. Pipeline không thiết lập lời nhắc riêng khi im lặng. |

## 6. Tái lập

Môi trường Windows, Python 3.12.10, Pipecat 1.18.0, Chrome 158.0.8127.108, Intel Core i7-12700H và RTX 3060 Laptop. Chrome và bot kết nối qua loopback. Bot kết nối qua Internet bằng Deepgram SDK 7.23.0 và OpenAI SDK 3.68.0. Piper 1.9.1 tổng hợp trên máy thử.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e '.[dev,local]'
if (!(Test-Path -LiteralPath .env)) { Copy-Item .env.example .env }
```

Đặt khóa Deepgram và Groq trong file cục bộ `.env.voice-cloud.local`. Lệnh dưới đây chỉ đưa hai giá trị cần thiết vào tiến trình con. `OPENAI_API_KEY` là tên biến mà adapter OpenAI đọc khi kết nối endpoint Groq.

```powershell
@'
import os
import subprocess
import sys
from dotenv import dotenv_values

keys = dotenv_values(".env.voice-cloud.local", interpolate=False)
env = {
    **os.environ,
    "DEEPGRAM_API_KEY": keys["DEEPGRAM_API_KEY"],
    "OPENAI_API_KEY": keys["GROQ_API_KEY"],
    "AGENT_LANGUAGE": "vi",
    "STT_PROVIDER": "deepgram",
    "STT_MODEL": "nova-3",
    "STT_KEYTERMS": dotenv_values(".env.example", interpolate=False)["STT_KEYTERMS"],
    "LLM_PROVIDER": "openai",
    "LLM_BASE_URL": "https://api.groq.com/openai/v1",
    "LLM_MODEL": "openai/gpt-oss-120b",
    "LLM_TEMPERATURE": "0",
    "LLM_MAX_TOKENS": "300",
    "TTS_PROVIDER": "piper",
    "TTS_MODEL": "",
    "TTS_VOICE": "vi_VN-vais1000-medium",
    "KB_TOP_K": "1",
    "KB_MIN_SCORE": "0.2",
    "VAD_STOP_SECS": "0.6",
    "VAD_CONFIDENCE": "0.7",
    "ALLOW_INTERRUPTIONS": "true",
}
for args in (["check", "--online"], ["run", "--host", "127.0.0.1"]):
    subprocess.run([sys.executable, "-m", "voice_agent.cli", *args], env=env, check=True)
'@ | .\.venv\Scripts\python.exe -
```

Mở [Pipecat Playground](http://127.0.0.1:7860/client), bấm **Connect**, cho phép mic và đợi lời chào. Nếu nút **Connect** vẫn hiện sau khi khởi tạo thiết bị, bấm lại để thiết lập phiên SmallWebRTC.

### Câu ngắn và lúc dịch vụ chạm hạn mức

Danh sách gợi ý Nova-3 trong `.env.example` bổ sung “Cảm ơn” và “Xin chào”. Khi VAD phát hiện một lượt nói nhưng STT không chốt được chữ, bot xin người dùng nhắc lại bằng ngôn ngữ đã chọn. Pipecat giới hạn một lời nhắc cho các lượt rỗng liên tiếp. Khi có transcript, bot xử lý xã giao hoặc tra FAQ như bình thường.

Ở lượt hỏi kiến thức, bộ xác minh xét phần thao tác được yêu cầu khi người nói nhắc đến một lệnh trước rồi đính chính. Ví dụ “Em biết git diff --staged rồi. Muốn xem phần chưa stage” yêu cầu `git diff`. Khi API trả HTTP 429, bot thông báo dịch vụ đã chạm hạn mức và đề nghị thử lại sau. Log ghi `reason=rate_limit`. Các lượt lỗi dịch vụ được tính riêng khi chấm độ đúng. [Phép thử và transcript](docs/EVALUATION.md#7-kiểm-tra-lại-sau-bàn-giao).

Để thử model dự phòng cùng endpoint và key Groq, đổi giá trị `LLM_MODEL` trong đoạn PowerShell trên thành `openai/gpt-oss-20b`. Cả 120B và 20B đều thử chọn lại chủ đề khi lần gọi tool sai định dạng. Để tách riêng ảnh hưởng của LLM, cấu hình đối chiếu giữ Deepgram và Piper, thay ba giá trị thành `LLM_PROVIDER=llamacpp`, `LLM_MODEL=qwen2.5-3b-instruct`, `LLM_BASE_URL=http://127.0.0.1:8087/v1`, rồi chạy llama-server theo ví dụ dưới với `--port 8087 -c 8192`.

### Phương án cục bộ

Tải [GGUF Q4_K_M của Qwen](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF) và [llama.cpp b13171](https://github.com/ggml-org/llama.cpp/releases/tag/b13171) để chạy endpoint cục bộ.

```powershell
.\llama-server.exe -m .\qwen2.5-3b-instruct-q4_k_m.gguf --alias qwen2.5-3b-instruct --host 127.0.0.1 --port 8083 --jinja -ngl 99 -c 4096
```

Chọn các giá trị dưới đây trong `.env` rồi gọi `voice-agent check --online` và `voice-agent run`. Faster Whisper và Piper tải model ở lần dùng đầu. Có thể đặt `STT_MODEL` thành đường dẫn tuyệt đối đến thư mục model Faster Whisper đã tải.

```dotenv
LLM_PROVIDER=llamacpp
LLM_BASE_URL=http://127.0.0.1:8083/v1
LLM_MODEL=qwen2.5-3b-instruct
LLM_TEMPERATURE=0
STT_PROVIDER=whisper
STT_MODEL=small
TTS_PROVIDER=piper
TTS_MODEL=
TTS_VOICE=vi_VN-vais1000-medium
ALLOW_INTERRUPTIONS=true
```
