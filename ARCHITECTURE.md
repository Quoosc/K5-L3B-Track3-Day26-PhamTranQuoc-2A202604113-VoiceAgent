# Kiến trúc Bạn học Git

## 1. Tổng quan

Bạn học Git là trợ lý giọng nói tiếng Việt cho người mới dùng Git qua dòng lệnh. Phạm vi gồm tạo hoặc sao chép kho, kiểm tra trạng thái tệp, staging, diff, commit, lịch sử, nhánh và remote. FAQ có 15 mục. Những câu như ký GPG, Git LFS và rebase tương tác nằm ngoài tài liệu của trợ lý.

```mermaid
flowchart LR
    Mic["Mic trình duyệt"] --> Transport["SmallWebRTC"]
    Transport --> STT["STT"]
    STT --> Turn["Silero VAD + bộ gom lượt"]
    Turn --> LLM["LLM"]
    LLM <-->|search_knowledge| KB["knowledge/faq.md"]
    LLM --> TTS["TTS"]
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
| STT | Deepgram Nova-3 streaming | Tiếng Việt, gợi ý thuật ngữ Git bằng `STT_KEYTERMS` |
| LLM | Groq `openai/gpt-oss-120b` qua adapter OpenAI | Temperature 0, cấu hình chốt tối đa 600 token |
| TTS | Piper, giọng Việt `vi_VN-vais1000-medium` | Speed 1.0 |
| VAD | Silero và chiến lược chốt lượt mặc định của Pipecat | Dừng sau 0.6 s, confidence 0.7, cho ngắt lời |
| Knowledge base | FAQ Git 15 mục, tra unigram và bigram có trọng số IDF | Top 1, ngưỡng 0.2 |

Deepgram nhận dạng tiếng Việt dạng streaming. Gợi ý STT gồm từ chuyên ngành như Git, staging và commit. Groq xử lý yêu cầu gọi tool và tạo câu trả lời. Danh sách model của API trên tài khoản dùng để đo có `openai/gpt-oss-120b`. Piper phát tiếng Việt từ máy thử. [Deepgram Keyterm Prompting](https://developers.deepgram.com/docs/keyterm), [Groq Tool Use](https://console.groq.com/docs/tool-use/overview), [Piper TTS](https://reference-server.pipecat.ai/en/stable/api/pipecat.services.piper.tts.html).

## 3. Grounding và quyền riêng tư

Prompt yêu cầu gọi `search_knowledge` trước câu hỏi kiến thức, giới hạn lời đáp vào nội dung tool cung cấp và từ chối nếu mục tìm thấy thiếu chi tiết được hỏi. Câu mơ hồ được hướng dẫn hỏi lại ngắn gọn. Bộ tìm kiếm bỏ dấu, tách n-gram, ưu tiên heading và cụm từ tương đương ghi trong comment `aliases`. Tool trả nội dung và tiêu đề FAQ, còn alias chỉ dùng lập chỉ mục.

Mỗi phiên ghi thời điểm, vai trò và nội dung văn bản. Phần trả lời có cờ `interrupted` khi lượt bị cắt. Log chẩn đoán tool ghi heading, điểm và `found`. Giữ transcript thô, âm thanh và video ngoài Git. Chỉ dùng trích đoạn cần chấm trong tài liệu đánh giá. [Prompt](src/voice_agent/prompts.py), [retrieval](src/voice_agent/knowledge.py), [tool](src/voice_agent/tools.py), [transcript](src/voice_agent/transcript.py).

## 4. Thí nghiệm tuning

Baseline starter dùng OpenAI dừng ở kiểm tra khóa. Phiên cục bộ `6274abd3` kết nối WebRTC và thu được transcript, nhưng đường đáp Qwen chậm và có lượt bị hủy. Bốn cấu hình so sánh tính từ baseline **cloud** với cùng Deepgram, Groq, Piper, FAQ, prompt và phần cứng. Mỗi cấu hình khởi động agent riêng và dùng cùng năm đoạn WAV của câu 1, 4, 8, 11, 20. Câu 11 có khoảng ngập ngừng 0.56 s giữa hai vế.

Nguồn nói là Piper tiếng Việt phát qua Web Audio vào track mic ảo của Chrome. Trình duyệt truyền audio qua SmallWebRTC. Độ trễ tính từ cuối đoạn nói đã cắt im lặng đến cửa sổ audio đầu tiên trên track đáp có RMS trên 0.009. Cả hai mốc dùng đồng hồ `performance.now()` trên cùng trang. Cửa sổ đo 512 mẫu ở 48 kHz. Phép đo gồm buffer giải mã WebRTC ở client và chưa gồm độ trễ loa vật lý. Giọng tổng hợp và mạng trong một buổi đo giới hạn khả năng khái quát.

| Phiên | VAD (s) | Token tối đa | Câu 1 (s) | Câu 4 (s) | Câu 8 (s) | Câu 11 (s) | Câu 20 (s) | TB (s) | Bị cắt hoặc tách | Đúng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `343c012a` | 0.2 | 300 | 1.716 | 3.091 | 2.127 | 4.166 | 2.406 | 2.701 | 3 | 4/5 |
| `84557b6e` | 0.6 | 300 | 2.527 | 3.254 | 2.617 | 2.399 | 2.030 | 2.566 | 1 | 3/5 |
| `55282644` | 1.0 | 300 | 3.680 | 2.881 | 3.228 | 3.203 | 2.059 | 3.010 | 0 | 3/5 |
| `297ffa63` | 0.6 | 600 | 3.598 | 3.041 | 4.532 | 5.527 | 4.056 | 4.151 | 0 | 4/5 |

Tính trung bình bằng năm lượt có audio đáp ở mỗi hàng. Lượt không có audio sẽ mang kết quả sai và bị loại khỏi trung bình latency. Câu trong phạm vi đạt khi có lời đáp đúng thao tác FAQ dù STT sai vài từ. Câu 4 ở 0.2 s được tính đúng nội dung dù bot đáp hai lần. Đếm một lần cắt hoặc tách trên mỗi câu phát nếu transcript bị cụt vế hoặc phát sinh nhiều lượt user. Đây là dấu hiệu ở cấp hội thoại. Lỗi nhận sai từ đơn được ghi riêng.

Chọn **0.6 s và 600 token** cho bản đánh giá cuối và demo. Ở mốc 300 token, 0.6 s có trung bình thấp nhất và giữ câu ngập ngừng 11 thành một lượt. Cấu hình 0.2 s đúng thêm một câu nhưng tách câu 4 và 11 thành nhiều lượt. Cấu hình 1.0 s giữ trọn mạch câu trong mẫu nhưng chậm hơn 0.445 s so với 0.6 s ở cùng giới hạn 300 token, đồng thời vẫn nghe sai từ ở câu 1 và 4.

Lần chạy đủ 20 câu đầu tiên ở 300 token có một câu từ chối bị cắt. Giữ VAD 0.6 s và nâng giới hạn lên 600 token cho kết quả 4/5 ở lần thử năm câu, trung bình 4.151 s. Phiên 600 token có thời gian chạy chồng với chuẩn bị demo trên máy thử. Chênh lệch thời gian giữa hai phiên còn chịu ảnh hưởng của tải máy và đáp ứng cloud.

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
và p90 theo hạng gần nhất. Kết quả trước/sau và đối chiếu cùng phiên có tại
[Đánh giá, mục 5](docs/EVALUATION.md#5-bài-nâng-cao-c--đo-latency-tự-động).

## 5. Xử lý tình huống

| Tình huống | Cơ chế |
| --- | --- |
| Ngoài tài liệu | Prompt yêu cầu từ chối khi tool không tìm thấy nội dung hỗ trợ. |
| Câu mơ hồ hoặc STT nghe sai | Trong phiên `84557b6e`, câu 1 mất phần hỏi và bot hỏi lại. Câu 4 bị nhận sai từ “file” và bot từ chối. |
| Ngắt lời | Phiên demo `50f246e2` nhận câu hỏi danh sách nhánh trong lúc đang phát đáp án về commit, dừng phản hồi cũ rồi trả lời bằng `git branch`. Khi tắt `ALLOW_INTERRUPTIONS`, Pipecat mute lượt người dùng trong lúc bot nói. |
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
    "STT_KEYTERMS": "Git,repo,commit,staging,stage,origin,remote,upstream,rebase,Git LFS,GPG",
    "LLM_PROVIDER": "openai",
    "LLM_BASE_URL": "https://api.groq.com/openai/v1",
    "LLM_MODEL": "openai/gpt-oss-120b",
    "LLM_TEMPERATURE": "0",
    "LLM_MAX_TOKENS": "600",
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
