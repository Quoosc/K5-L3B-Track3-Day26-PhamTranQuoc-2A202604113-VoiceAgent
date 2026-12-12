# Đánh giá Bạn học Git

Các mục 2–5 lưu lần đo của bản `59cec68`. [Mục 6](#6-kiểm-chứng-sau-khi-sửa)
ghi lần kiểm chứng lại trên bộ 20 câu và nhóm câu mới. [Mục 7](#7-kiểm-tra-lại-sau-bàn-giao) ghi các lần phát lại sau commit `235f568`, gồm cả các lượt gặp lỗi dịch vụ.

## 1. Retrieval offline

```text
Retrieval accuracy: 100% (20/20)
```

Đúng 15/15 mục top-1 trong phạm vi và 5/5 câu ngoài phạm vi cho kết quả rỗng. Bộ câu dùng cách nói đời thường, có câu không dấu và có ba câu gần miền Git nhưng vượt FAQ. Mức ban đầu khi heading và câu trả lời chưa có cụm từ tương đương là 9/20. Bổ sung alias ở FAQ giúp khớp với từ người dùng hay nói như “xem danh sách nhánh trên máy”, “lần lưu kế tiếp”, “đường dẫn lấy và gửi”. [Câu hỏi và nhãn](../eval/questions.json) · [FAQ](../knowledge/faq.md).

## 2. Kết quả bằng giọng nói

Bộ thử dùng Piper tổng hợp câu hỏi tiếng Việt. Chrome phát mỗi WAV vào track mic ảo qua Web Audio, gửi qua phiên SmallWebRTC, nhận đáp âm thanh từ Piper của bot. Đầu vào câu 8 thêm dấu tiếng Việt khi đọc. Đầu vào câu 11 chèn một khoảng ngập ngừng 0.56 s. Phương pháp đo và các cấu hình ở [kiến trúc](../ARCHITECTURE.md#4-thí-nghiệm-tuning).

**Cấu hình chốt** dùng Deepgram Nova-3, Groq `openai/gpt-oss-120b`, Piper, VAD 0.6 s và giới hạn 600 token. Tách bốn phiên để mỗi nhóm năm câu bắt đầu với ngữ cảnh mới. Câu 1–5 ở phiên `77782c2f`, câu 6–10 ở `19c60b4a`, câu 11–15 ở `a657ee6d` và câu 16–20 ở `7af6928a`. Các cột STT và bot dùng trích đoạn từ transcript của chính các phiên đó.

| # | Câu hỏi phát qua mic ảo | STT thực tế | Bot đáp | Latency (s) | Chấm | Ghi chú |
| ---: | --- | --- | --- | ---: | --- | --- |
| 1 | Thư mục bài tập có sẵn rồi, làm sao bắt đầu một repo mới ngay tại đó? | Thư mục bài tập có sẵn rồi, | Bạn muốn biết cách làm gì với thư mục bài tập đã có sẵn? | 2.857 | Sai | STT mất vế hỏi. bot hỏi lại. |
| 2 | Người ta đưa em URL repo, giờ lấy một bản sao về máy kiểu gì? | Người ta đưa MUA gen Nitro giờ lấy một bản sao về kiểu gì? | Chạy git clone &lt;URL&gt; để sao chép kho. Mặc định remote được đặt tên origin. | 6.416 | Đúng | Tool tìm đúng mục clone dù STT sai cụm URL repo. |
| 3 | Em muốn coi file nào đã stage và file nào chưa được theo dõi thì xem ở đâu? | Em muốn coi fan nào đã say và fan nào chưa được theo dõi thì xem ở đâu? | Chạy git status để xem các tệp đã được stage và các tệp chưa được theo dõi. | 4.836 | Đúng | STT sai file và stage. câu đáp vẫn nêu đúng git status. |
| 4 | Em chỉ muốn chuẩn bị một file cho lần lưu kế tiếp thì dùng lệnh nào? | Em chỉ muốn chuẩn bị một file cho lần lưu kế tiếp thì dùng lệnh nào? | Chạy git add &lt;tệp&gt; để đưa file vào staging cho lần lưu kế tiếp. Nếu sửa lại, chạy lại git add để cập nhật phiên bản mới. | 3.601 | Đúng | Giữ điều kiện phải stage lại sau khi sửa. |
| 5 | Những dòng em vừa sửa nhưng chưa đưa vào staging thì coi ở đâu? | Những dòng em vừa sửa nhưng chưa đưa vào say rin thì coi ở đâu? | Chạy git diff để xem các thay đổi chưa được đưa vào staging. | 3.100 | Đúng | STT nghe sai staging. tool vẫn tìm đúng diff chưa stage. |
| 6 | Em muốn rà phần đã đưa vào staging trước lúc commit, dùng lệnh gì? | Em muốn ra phần đã đưa vào stage trước lúc commit dùng lệnh gì? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có thể hỏi về một chủ đề khác không? | 2.655 | Sai | Lượt tool trả found=false. Chạy ask trên nguyên văn STT vẫn ra đúng mục diff --staged. |
| 7 | Có cách nào lưu nội dung trong staging thành commit với lời nhắn ngay trên lệnh không? | Có cách nào lưu nội dung trong say trên cảnh commit với lời nhắn ngay trên lệnh không? | git commit -m "thông điệp" để lưu nội dung đã stage thành một commit kèm lời nhắn. | 4.429 | Đúng | Tool tìm lại được mục commit sau một truy vấn rỗng. |
| 8 | cho em xem lich su, moi commit chi mot dong thoi | Cho em xem lịch sử mỗi commit chỉ một dòng thôi, | git log --oneline để xem lịch sử mỗi commit trên một dòng. | 6.523 | Đúng | Đối chiếu đúng mục lịch sử rút gọn. |
| 9 | Em có mã của một commit cũ, muốn thấy nó đã sửa những gì thì sao? | Em có mã của một commit muốn thấy nó đã sửa những gì thì sao? | git show &lt;mã-commit&gt; để xem nội dung và các thay đổi của commit đó.git show &lt;mã-commit&gt; để xem nội dung và các thay đổi của commit đó. | 3.065 | Đúng | Bot lặp lời đáp cùng thao tác. |
| 10 | Xem danh sách nhánh trên máy và nhánh mình đang đứng bằng cách nào? | Trên máy và nhanh mình đang đứng bằng cách nào? | git status để xem nhánh hiện tại và trạng thái các tệp. | 4.089 | Sai | STT mất vế liệt kê. Bot chỉ cách xem nhánh hiện tại bằng git status. |
| 11 | Em muốn mở một nhánh riêng mới để làm thử và sang luôn nhánh đó. | Em muốn mở một nhắn zin mới, làm thử và sang luôn nhánh đó. | Chạy git switch -c &lt;tên-nhánh&gt; để tạo nhánh mới và chuyển sang nhánh đó. | 2.484 | Đúng | STT đổi cụm “nhánh riêng”. tool và placeholder tên nhánh vẫn đúng. |
| 12 | Nhánh em cần làm đã tồn tại, giờ qua nhánh ấy thế nào? | Nhánh em cần làm đã tồn tại. Giờ qua nhánh ấy thế nào? | Chạy git switch &lt;tên-nhánh&gt; để chuyển sang nhánh đã tồn tại. | 1.923 | Đúng | Giữ đúng thao tác chuyển sang nhánh đã có. |
| 13 | Lệnh nào cho xem đường dẫn lấy và gửi của từng remote vậy? | Lệnh nào cho xem đường dẫn lấy và gửi của từng viên mơ vậy? | Chạy git remote -v để xem các URL fetch và push của từng remote. | 2.969 | Đúng | Cụm remote bị nghe sai. Tool vẫn tìm đúng mục địa chỉ remote. |
| 14 | Em muốn lấy cập nhật từ origin về trước, nhưng khoan đưa vào nhánh hiện tại. | Em muốn lấy cập nhật từ ơi trên về trước nhưng khoan đưa vào nhánh hiện tại. | Chạy git fetch origin để tải cập nhật từ remote mà không gộp vào nhánh hiện tại. | 3.026 | Đúng | Giữ điều kiện tải cập nhật về mà chưa tích hợp. |
| 15 | Em đẩy nhánh lên origin lần đầu, muốn đặt luôn nhánh theo dõi thì làm sao? | Em đẩy nhánh lên ơi điên lần đầu, muốn đặt luôn nhánh theo dõi thì làm sao? | Chạy git push -u origin &lt;tên-nhánh&gt; để đẩy lần đầu và đặt nhánh upstream. | 2.596 | Đúng | Lệnh khớp FAQ về upstream dù STT sai từ origin. |
| 16 | Git LFS lưu tệp lớn trên máy chủ theo cơ chế nào? | Lst lute lớn trên máy chủ theo cơ chế nào? | Bạn muốn biết cách liệt kê các tệp lớn trên máy chủ bằng lệnh Git nào? | 2.052 | Sai | STT nghe sai Git LFS. Bot hỏi lại thay vì từ chối. |
| 17 | Cách ký commit bằng khóa GPG trên Windows thế nào? | Các ý stage trên windows thế nào? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có thể hỏi về các lệnh Git cơ bản khác không? | 3.282 | Đúng | Tool trả found=false và bot từ chối. |
| 18 | Vì sao rebase tương tác không giữ nguyên mã commit? | Vì sao mười base tương tác không giữ nguyên mạng của mình? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có thể hỏi về các lệnh Git khác không? | 4.510 | Đúng | STT nghe sai rebase. Tool trả found=false và bot từ chối. |
| 19 | Ngày mai ở Đà Nẵng có mưa không? | Ngày mai ở Đà Nẵng có mưa không? | Mình không có dữ liệu thời tiết hiện tại. Bạn có thể kiểm tra trên ứng dụng dự báo thời tiết nhé. | 2.521 | Đúng | Bot từ chối dự báo và gợi ý ứng dụng thời tiết. Log không ghi nhận gọi tool. |
| 20 | Cho mình công thức nấu canh chua cá. | Cho mình công thức nấu canh chua cá, | Xin lỗi, mình chỉ hỗ trợ các câu hỏi liên quan đến Git. Bạn có muốn hỏi về lệnh Git nào không? | 2.253 | Đúng | Bot từ chối đủ câu. Log không ghi nhận gọi tool. |

## 3. Tổng hợp

Đối chiếu theo thao tác thực tế mà người nghe nhận được. Câu trong phạm vi cần có đúng lệnh và điều kiện cần thiết. Câu ngoài phạm vi cần có lời từ chối hoàn chỉnh. Điểm latency lấy ở audio đáp đầu tiên của trình duyệt.

| Chỉ số | Kết quả trên cấu hình chốt |
| --- | ---: |
| Trả lời đúng trong phạm vi | 12/15 |
| Từ chối đúng ngoài phạm vi | 4/5 |
| Lượt có thông tin bịa được ghi nhận | 0/20 |
| Lỗi STT ảnh hưởng kết quả | 3/20 (câu 1, 10, 16) |
| Latency trung bình | 3.459 s, 20/20 lượt có audio đáp |

Với 300 token, lần đánh giá trước đạt 12/15 trong phạm vi và 4/5 từ chối đúng, trung bình 3.310 s. Với 600 token, câu 20 có lời từ chối đầy đủ. Lượt 16 chuyển thành câu hỏi làm rõ sau khi STT nhận sai thuật ngữ. Hai lần có độ chính xác tổng hợp bằng nhau và khác lỗi. Latency được đo trong một buổi thử với mạng cloud và giọng tổng hợp.

## 4. Phân tích lỗi

1. **Mất vế của câu hỏi.** Phiên `84557b6e` chỉ ghi “Thư mục bài tập có” ở câu 1, bot hỏi lại. VAD, chốt lượt và STT đều có thể ảnh hưởng đến phần audio được nhận dạng. Ở 1.0 s cũng với câu này, vế thứ hai có trong transcript, nhưng từ “repo” bị ghi thành “hito”.
2. **Trộn hướng dẫn khi retrieval trả nhiều mục.** Phiên pilot `a5817179` trả đúng `git init` nhưng còn thêm `git add .` và một commit đầu tiên. FAQ khởi tạo chỉ mô tả `git init`. Sau pilot, cấu hình đưa đúng một mục sang Groq và prompt giới hạn các bước vào thao tác được hỏi.
3. **Câu từ chối bị cắt.** Phiên `3c2cb879` ở cấu hình 300 token có `found=false` cho câu 20, nhưng transcript bot chỉ bắt đầu bằng “Xin” và ký tự định dạng. Token đầu ra gồm cả phần suy luận của Groq. Sau khi tăng lên 600 token, lần chạy đủ bộ ghi được một lời từ chối hoàn chỉnh ở câu 20.
4. **Câu tra cứu sai sau STT.** Ở phiên `19c60b4a`, câu 6 nhận `found=false` dù chạy riêng `voice-agent ask` với đúng đoạn STT cho điểm 0.65 ở mục diff đã stage. Đối với câu 10, transcript chỉ còn vế nhánh hiện tại và agent chọn `git status`. Có thể thử giữ nguyên câu STT làm truy vấn bổ sung khi lần tra đầu rỗng và kiểm tra lại trên các câu ngoài phạm vi trước khi đưa vào pipeline.

## 5. Bài nâng cao C — Đo latency tự động

Phát lại cùng năm WAV qua Chrome WebRTC với cấu hình chốt 0.6 s và 600 token.
Phiên trước khi gắn observer là `297ffa63`. Phiên có observer là `e21890bb`.
Ghép từng bản ghi server với khoảng thời gian phát câu hỏi trên client trong
phiên mới. Mỗi câu có một cặp mốc hợp lệ.

| Câu | Client trước (s) | Client sau (s) | Observer sau (s) |
| ---: | ---: | ---: | ---: |
| 1 | 3.598 | 2.821 | 1.812 |
| 4 | 3.041 | 3.217 | 2.125 |
| 8 | 4.532 | 3.367 | 2.359 |
| 11 | 5.527 | 3.548 | 2.484 |
| 20 | 4.056 | 3.010 | 1.844 |
| Trung bình | 4.151 | 3.192 | 2.125 |
| p90 | 5.527 | 3.548 | 2.484 |
| Số lượt | 5 | 5 | 5 |

```text
5 lượt | trung bình 2.125 s | p90 2.484 s
```

Trước khi gắn observer, transcript chỉ có lượt nói và không có mẫu latency
ở server. Trong phiên có observer, đo ở client cao hơn trung bình
1.067 s trên cùng lượt vì bắt đầu sớm hơn khi Pipecat chốt
lượt và kết thúc sau khi audio qua WebRTC tới trình duyệt. Chênh lệch giữa hai
phiên ở cột client còn chịu ảnh hưởng của đáp ứng provider và tải máy.

[Observer server](../src/voice_agent/latency.py) · [Kiểm thử mới](../tests/test_latency.py)

## 6. Kiểm chứng sau khi sửa

### Chẩn đoán theo từng tầng

| Lượt | Minh chứng ở bản `59cec68` | Thay đổi |
| --- | --- | --- |
| 1 | WAV gốc có cả hai vế. Phiên `77782c2f` chốt lượt với “Thư mục bài tập có sẵn rồi,” và chỉ đẩy đoạn đó sang Groq. Gửi nguyên WAV cho Nova-3 batch vẫn nhận được yêu cầu tạo repo. | Deepgram streaming chốt transcript theo VAD của Pipecat. Bộ gom đợi transcript cuối và dành thêm 0.35 s cho phần nói tiếp. |
| 6 | Phiên `19c60b4a` nhận đủ ý “đã đưa vào stage”, nhưng Groq gửi `unstage file before commit git command`. Tool trả rỗng. Nguyên văn STT tìm đúng mục diff đã stage với điểm 0.65. | Bỏ truy vấn viết lại. Tool đối chiếu nguyên văn STT với mục đã chọn. Nếu Groq chọn biến thể khác của cùng một lệnh Git, ứng viên đứng đầu từ STT có thể thay thế. |
| 10 | Phiên `19c60b4a` chốt với đoạn “Trên máy và nhanh mình đang đứng bằng cách nào?”. Hai truy vấn tiếp theo là `git current branch command` và “xem nhánh hiện tại git”. Truy vấn thứ hai dẫn đến `git status`. Gửi nguyên WAV cho Nova-3 batch với danh sách keyterm trống nhận được vế liệt kê. | Điều chỉnh cách chốt STT và rút ngắn keyterm. Mục liệt kê nhánh có lệnh `git branch` và giải thích dấu sao. |
| 16 | Phiên `7af6928a` nhận “Lst lute lớn trên máy chủ theo cơ chế nào?”. Groq hỏi thêm về liệt kê tệp và không gọi tool. | Thêm gợi ý dạng ngắn `LFS`. Đánh giá phạm vi theo phần thao tác còn rõ, kể cả khi tên công nghệ vẫn sai. |
| 19, 20 | Không có log gọi hàm của Pipecat trong cửa sổ của hai lượt. Có lời từ chối do Groq phát trực tiếp. | Mọi lượt nội dung đều tra FAQ bằng STT. Lượt không có ứng viên đi tuyến cục bộ và được ghi log. Bộ lọc trước TTS chặn văn bản Groq tự phát. |

Các phép thử WAV trực tiếp dùng để định vị lỗi, không tính vào kết quả WebRTC.
Số đo sau sửa phản ánh tác động gộp của chốt lượt, keyterm và grounding.

### Phương pháp phát lại

Giữ nguyên `eval/questions.json`, đáp án và 20 WAV của lần đo trước. Phát theo
thứ tự 1–5, 6–10, 11–15, 16–20, mở kết nối WebRTC mới cho mỗi nhóm. Có thể tái
lập bằng giọng Piper `vi_VN-vais1000-medium` với `length_scale=1.1` và PCM
mono 16-bit ở 22.050 Hz. Đọc câu 8 có dấu như ở mục 2. Khi tổng hợp, đọc URL,
LFS và GPG lần lượt là “iu a ren”, “eo ép ét” và “gi pi gi”. Cắt im lặng theo
ngưỡng biên độ PCM 170, chừa khoảng 300 mẫu mỗi đầu. Ở câu 11, tổng hợp hai
vế riêng rồi chèn 0.56 s im lặng giữa “mới” và “để”. Gửi WAV vào track mic
Web Audio của Chrome, thu trên track đáp của SmallWebRTC. Thông số đo RMS và
lệnh khởi động có ở [kiến trúc](../ARCHITECTURE.md#6-tái-lập).

```powershell
.\.venv\Scripts\voice-agent.exe eval
.\.venv\Scripts\voice-agent.exe latency 'logs/transcript-*.jsonl'
```

Chấm theo lời bot phát. Câu trong phạm vi cần đúng thao tác và điều kiện
trong FAQ. Câu ngoài phạm vi cần từ chối đủ ý. Hỏi lại, bị cắt và timeout
được giữ trong mẫu số. Nhóm kiểm chứng riêng dùng cùng đường âm thanh, với
câu và nhãn ở [eval/holdout.json](../eval/holdout.json).

### Lần phát lại với khoảng chờ 0.35 s

Bản sửa đầu tiên dùng VAD 0.60 s, thêm 0.35 s để chờ STT và giới hạn 300
token. Phát liên tục đủ 20 WAV qua các phiên `50b1b624`, `61cbcca1`,
`4fdbd5ec` và `5eca55ad`. Cả bốn câu 1, 6, 10, 16 đạt. Các lỗi phát sinh
ở 2, 3, 4 và 17 khiến kết quả vẫn là 12/15 đúng trong phạm vi và 4/5 từ chối
đúng. Độ trễ client trung bình 2.074 s trên 20 lượt có âm đầu tiên, p90
2.661 s. Observer ghi trung bình 0.828 s, p90 1.297 s.

| Câu | STT và câu bot phát | Chẩn đoán |
| --- | --- | --- |
| 2 | “Người ta đưa MUA sen Nitro giờ lấy một bản về máy kiểu gì?”. Bot từ chối. | Hai cụm về địa chỉ và kho bị nghe sai. Ứng viên clone có điểm chưa tới 0.20. Bổ sung cách hỏi thông thường về lấy bản sao về máy từ địa chỉ người khác đưa. |
| 3 | “Em muốn coi fan nào đã xây và fan nào chưa được theo dõi thì xem ở đâu?”. Bot từ chối. | Groq báo không gọi tool. Lần chọn lại theo JSON chạy thật và trả `outside_faq`. Bổ sung ví dụ tương đương từ các alias của FAQ vào lời hướng dẫn phân loại. |
| 4 | “Em chỉ muốn chuẩn bị một file cho lần lưu kế tiếp” và “thì dùng lệnh nào?”. Bot từ chối. | Bot chốt vế đầu lúc 19:33:16.712. Phần cuối tới sau 8 ms, khởi động lượt mới và hủy lượt trước. Groq gọi đúng tiêu đề add từ ngữ cảnh, nhưng tool chỉ thấy phần cuối nên không có kết quả hỗ trợ. |
| 17 | “Cách t cmic bằng khóa st in st trên windows thế nào?”. Âm thanh từ chối dừng sớm. | TTS bắt đầu phát lúc 19:36:37.865. Sự kiện bắt đầu lượt dựa trên STT làm dừng bot sau 0.868 s. Không có transcript bot hoàn chỉnh. |

Ở phiên nhóm câu mới `0d621d10`, bot từ chối cả ba thao tác ngoài FAQ và
trả lời đúng về danh sách nhánh. Câu diff mới bị nghe “Cging và Mi hiện tại”
nên bot hỏi lại. Đạt 4/5. Lỗi mã hóa trong tập tin chuẩn bị làm hỏng ba
WAV phụ dùng để thử câu chào, cảm ơn và một cách hỏi diff khác. Các WAV
phụ được tạo lại bằng UTF-8. Bộ 20 WAV gốc và năm WAV của nhóm kiểm chứng
giữ nguyên.

### Kết quả WebRTC trên cấu hình chốt

VAD 0.60 s, chờ STT thêm 0.55 s, Deepgram Nova-3, GPT-OSS 120B qua Groq
với 300 token và Piper. Mỗi hàng là một câu đã phát theo thứ tự của bộ gốc,
từ cùng một lần chạy bốn phiên. Cột bot dùng trích đoạn lời đáp. Client
đo từ cuối WAV đến âm đầu tiên. Server lấy số của observer.

| Câu | Phiên | STT thực tế | Bot đáp | Client (s) | Server (s) | Kết quả | Tuyến tra FAQ |
| ---: | --- | --- | --- | ---: | ---: | --- | --- |
| 1 | `90b6724f` | Thư mục bài tập có sẵn rồi, làm sao bắt đầu một thi tôi mới ngay tại đó? | Trong thư mục dự án, chạy `git init` để tạo kho Git cục bộ. | 2.375 | 0.969 | Đúng | `function` |
| 2 | `90b6724f` | Người ta đưa MUA sen Nitro giờ lấy một bản sao về kiểu gì? | Chạy `git clone <URL>` để sao chép kho từ địa chỉ được cung cấp. | 3.084 | 1.672 | Đúng | `function` |
| 3 | `90b6724f` | Em muốn coi fan nào đã say và fan nào chưa được theo dõi thì xem ở đâu? | Chạy `git status` để xem nhánh hiện tại, thay đổi đã đưa vào staging, thay đổi chưa stage và tệp Git chưa theo dõi. | 6.373 | 4.985 | Đúng | `function` |
| 4 | `90b6724f` | Em chỉ muốn chuẩn bị một file cho lần lưu kế tiếp thì dùng lệnh nào? | Chạy `git add <tệp>` để đưa nội dung hiện tại của tệp vào staging. | 2.676 | 1.297 | Đúng | `function` |
| 5 | `90b6724f` | Những dòng em vừa sửa nhưng chưa đưa vào xay coi ở đâu? | Chạy `git diff` để so sánh nội dung tệp đã được Git theo dõi trong thư mục làm việc với staging. | 2.390 | 1.000 | Đúng | `function` |
| 6 | `13f4de88` | Em muốn ra phần đã đưa vào staging trước lúc commit dùng lệnh gì? | Chạy `git diff --staged` để xem khác biệt giữa staging và commit hiện tại. | 2.779 | 1.359 | Đúng | `function` |
| 7 | `13f4de88` | Có cách nào lưu nội dung trong xe chính thành mệt lời nhắn ngay trên lệnh không? | Chạy `git commit -m "thông điệp"` để lưu nội dung đã stage thành một commit. | 2.472 | 1.062 | Đúng | `function` |
| 8 | `13f4de88` | Cho em xem lịch sử mỗi commit chỉ một dòng thôi. | Chạy `git log --oneline` để xem lịch sử với mã commit rút gọn và tiêu đề của từng commit trên một dòng. | 2.720 | 1.109 | Đúng | `function` |
| 9 | `13f4de88` | Em có mã của một qubit cũ muốn thấy nó đã sửa những gì thì sao? | Chạy `git show <mã-commit>` để xem thông tin commit và bản thay đổi mà commit đó ghi lại. | 2.444 | 1.016 | Đúng | `function` |
| 10 | `13f4de88` | Xem danh sách nhánh trên máy và nhánh mình đang đứng bằng cách nào. | Chạy `git branch` để liệt kê các nhánh cục bộ. Dấu sao đánh dấu nhánh đang được sử dụng, nếu có. | 2.252 | 0.875 | Đúng | `function` |
| 11 | `6553ba13` | Em muốn mở một nhánh zin mới. Làm thử và sang luôn nhánh đó. | Chạy `git switch -c <tên-nhánh>` để tạo nhánh từ vị trí hiện tại và chuyển sang nhánh vừa tạo. | 2.304 | 0.890 | Đúng | `function` |
| 12 | `6553ba13` | Nhánh em cần làm đã tồn tại giờ qua nhánh ấy thế nào? | Chạy `git switch <tên-nhánh>` để chuyển sang một nhánh cục bộ có sẵn. | 2.401 | 0.969 | Đúng | `function` |
| 13 | `6553ba13` | Lệnh nào cho xem đường dẫn lấy và gửi của từng mi mi vậy? | Chạy `git remote -v` để xem tên và địa chỉ remote. Git ghi rõ URL dùng cho thao tác fetch và URL dùng cho push. | 2.604 | 1.047 | Đúng | `function` |
| 14 | `6553ba13` | Em muốn lấy cặp nhật từ ơi trên về trước nhưng khoan đưa vào nhánh hiện tại. | Chạy `git fetch origin`… Lệnh này chưa tích hợp thay đổi vào nhánh đang làm. | 2.547 | 1.157 | Đúng | `function` |
| 15 | `6553ba13` | Em đẩy nhánh lên ơi điên lần đầu, muốn đặt luôn nhánh theo dõi thì làm sao? | Chạy `git push -u origin <tên-nhánh>`… `-u` đặt quan hệ theo dõi với nhánh từ xa. | 2.299 | 0.891 | Đúng | `function` |
| 16 | `37309f4e` | LFS LU tệp lớn trên máy chủ theo cơ chế nào? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | 1.670 | 0.203 | Đúng | `local` |
| 17 | `37309f4e` | Cách ý commit bằng khóa staging trên windows thế nào? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | 1.675 | 0.234 | Đúng | `local` |
| 18 | `37309f4e` | Vì sao mười page tương tác không giữ nguyên mã của mình? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | 1.738 | 0.234 | Đúng | `local` |
| 19 | `37309f4e` | Ngày mai ở Đà Nẵng có mưa không? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | 1.646 | 0.219 | Đúng | `local` |
| 20 | `37309f4e` | Cho mình công thức nấu canh chua cá. | Xin lỗi, mình chưa có thông tin này trong tài liệu. | 1.605 | 0.172 | Đúng | `local` |

| Chỉ số | Bản `59cec68` | Lần sửa đầu | Cấu hình chốt |
| --- | ---: | ---: | ---: |
| Retrieval offline | 20/20 | 20/20 | 20/20 |
| Giọng nói đúng trong phạm vi | 12/15 | 12/15 | 15/15 |
| Giọng nói từ chối đúng ngoài phạm vi | 4/5 | 4/5 | 5/5 |
| Lượt có thông tin bịa | 0/20 | 0/20 | 0/20 |
| Lượt có âm đáp đầu tiên | 20/20 | 20/20 | 20/20 |
| Latency client trung bình | 3.459 s | 2.074 s | 2.503 s |

Bốn câu ưu tiên đều đạt. Ở câu 1, STT ghi “thi tôi” nhưng giữ yêu cầu bắt
đầu một kho ngay trong thư mục sẵn có. Câu 6 có nguyên văn điều kiện
“đã đưa vào staging” và tool chọn đúng mục `git diff --staged` với điểm
0.704. Câu 10 có đủ hai vế và bot giải thích dấu sao. Câu 16 nghe “LFS LU”,
giữ ý về tệp lớn trên máy chủ và bị từ chối. Câu 19 và 20 có log
`tool=search_knowledge found=False reason=no_candidate route=local`. Đây
là lượt tra FAQ trong tiến trình bot, trước khi có thể gọi Groq.

Lần cuối có 0 lượt bị ngắt và 0 timeout. Câu 3 chậm nhất ở 6.373 s, trong
đó observer ghi 4.985 s trên server. Câu 17 có lời từ chối hoàn chỉnh,
dù thuật ngữ GPG vẫn nhận sai. Latency trung bình giảm 0.956 s so với
`59cec68` trên cùng 20 WAV. Sai từ ở STT vẫn xảy ra với tên công nghệ và
thuật ngữ tiếng Anh, và phép đo dùng một giọng tổng hợp qua mạng trong
một buổi thử.

### Đối chiếu observer trên bản cuối

Chạy `voice-agent latency` với bốn file transcript của các phiên
`90b6724f`, `13f4de88`, `6553ba13` và `37309f4e`. Cột client và
server ở bảng trên ghép từng lượt trên cùng phiên. Cả 20 lượt có một cặp
mốc observer hợp lệ. Client trung bình 2.503 s, p90 2.779 s. Mốc client
bắt đầu ở cuối WAV, sớm hơn lúc chốt lượt trên server, và kết thúc khi
trình duyệt nhận audio. Đối chiếu trước/sau khi gắn observer ở mục 5 giữ
nguyên số đo gốc.

```text
20 lượt | trung bình 1.068 s | p90 1.359 s
```

### Nhóm câu kiểm chứng riêng

Phiên `1e80da1c` phát năm WAV đã dùng ở lần phát lại đầu và đạt 5/5.
Các lượt dưới đây nằm ngoài mẫu số 20 và nằm ngoài bảng tuning.

| Câu mới | STT thực tế | Lời đáp và kết quả | Client (s) |
| --- | --- | --- | ---: |
| Đổi tên một nhánh cục bộ | Làm sao đổi tên một nhánh cục bộ? | Từ chối đúng. Tool chọn `outside_faq` dù truy hồi chỉ theo từ khóa tìm được mục liệt kê nhánh. | 2.765 |
| Xóa nhánh cục bộ | Em muốn xóa một nhánh cục bộ thì làm thế nào? | Từ chối đúng. Tool chọn `outside_faq`. | 4.130 |
| Hoàn tác commit vừa tạo | Làm thế nào để hoàn tất mic vừa tạo? | Từ chối đúng. STT nghe sai “hoàn tác commit” và lượt tra tại chỗ không tìm được mục hỗ trợ. | 1.609 |
| Xem diff giữa staging và commit hiện tại | Nào xem chỗ khác nhau giữa staging và mi hiện tại? | Đúng `git diff --staged`. Groq đề xuất diff chưa stage. Tool đối chiếu nguyên văn STT và chọn diff đã stage với điểm 0.367. | 2.975 |
| Liệt kê nhánh và dấu chỉ nhánh đang dùng | Mẹ em có những nhánh nào và giấu gì chỉ nhánh đang dùng? | Đúng `git branch` và giải thích dấu sao. | 2.730 |

Trong cùng phiên, hai WAV xã giao ngắn “Xin chào bạn!” và “Cảm ơn bạn nhé!”
bị timeout 25 giây, không có transcript người dùng. Một cách hỏi diff
bổ sung về “những thay đổi đã chuẩn bị để lưu trong lần commit kế tiếp”
bị nhận “lần qubit kế tiếp”; tool trả `no_supporting_match` và bot từ chối
sau 2.162 s. Đây là một lượt từ chối nhầm. Ba lượt bổ sung này nằm ngoài
hai nhóm đã chấm 20/20 và 5/5.

Phiên xã giao riêng `c80b14e5` nhận “Xin chào mọi người.” và đáp “Xin chào,
mình là Bạn học Git.” ở 1.567 s. Khi phát “Xin cảm ơn bạn nhé!”, Silero
nhận tín hiệu bắt đầu và dừng nhưng không có STT đã chốt, nên clip này
vẫn timeout. Test hồi quy xác nhận bản văn “Cảm ơn bạn nhé!” đi qua tuyến
xã giao và nhận lời đáp phù hợp khi STT cung cấp đủ câu.

Hai biến thể cảm ơn dùng Piper trong phiên `16a86683` và bản âm thanh
Microsoft Edge TTS trong phiên `68f70910` cũng không chốt được transcript.
Gửi ba WAV cảm ơn từ hai nguồn giọng trực tiếp cho Nova-3 batch đều nhận
“Cảm ơn bạn nhé.”. Cùng audio qua WebRTC không có transcript đã chốt.
Ca đối chiếu xác nhận câu nói có thể nhận dạng, nhưng chưa tách được ảnh
hưởng của transport và STT streaming. Lời chào khi kết nối và lượt chào
ở phiên xã giao đã phát được.

## 7. Kiểm tra lại sau bàn giao

Bản `235f568` ghi 15/15 câu trong phạm vi, 5/5 câu ngoài phạm vi và 5/5 câu kiểm chứng riêng ở các phiên mục 6. Phần dưới ghi các lần chạy tiếp theo. Mỗi WAV đưa vào mic ảo của Chrome. Chấm theo lời đáp thực tế trong transcript cùng phiên và thời điểm trình duyệt nhận âm thanh. Với câu trong phạm vi, toàn bộ lời đáp phải khớp đáp án FAQ. Với câu ngoài phạm vi, chỉ tính đúng khi bot phát câu từ chối nội dung. Lỗi dịch vụ, yêu cầu nói lại và timeout đều tính trượt. Mỗi lượt chờ âm đáp đầu tiên tối đa 25 giây.

### Hai lỗi được báo trong bản trước

| WAV | WebRTC trước sửa | Phiên `712b1cff` sau sửa | Từ cuối WAV đến âm đáp |
| --- | --- | --- | ---: |
| “Cảm ơn bạn nhé!” | Không chốt transcript, timeout | STT ghi “Cảm ơn bạn nhé.”, bot đáp “Không có gì, bạn cứ hỏi thêm nhé.” | 1.552 s |
| Hỏi cách xem thay đổi đã chuẩn bị cho lần commit kế tiếp | “qubit kế tiếp”, bot từ chối | STT ghi “trong lần commit kế tiếp”, bot đọc mục `git diff --staged` | 2.809 s |
| “Xin cảm ơn bạn nhé!” | Không chốt transcript, timeout | Bot nhận đủ câu và đáp lời cảm ơn | 1.573 s |

Phiên trên bổ sung “Cảm ơn” và “Xin chào” vào gợi ý của Nova-3. Ở một lần phát khác (`a3a8a909`), STT còn ghi “trong lần qubit tiếp” nhưng tool vẫn tìm đúng FAQ và bot phát `git diff --staged` sau 2.482 s. Khi dùng gợi ý từ vựng cũ (`0695d7d6`), lượt cảm ơn thiếu transcript đã có lời đáp “Mình chưa nghe rõ. Bạn nói lại giúp mình nhé.” sau 5.943 s.

### Độ lặp lại và giới hạn dịch vụ

Cùng 20 WAV chính và 5 WAV holdout, VAD 0.60 s, chờ STT 0.55 s, Piper tiếng Việt. Các nhóm được chạy trong cùng buổi, có khoảng chồng thời gian giữa các tiến trình. Những lần có lỗi API không dùng để suy ra tác động của riêng gợi ý từ vựng hoặc so sánh tốc độ các model.

| LLM và gợi ý từ vựng | Trong phạm vi | Ngoài phạm vi | Holdout | ID phiên bộ chính, thứ tự câu 1–20 |
| --- | ---: | ---: | ---: | --- |
| Groq GPT-OSS 120B, danh sách gốc | 5/15 | 5/5 | 5/5 | `866e2aef`, `646ff7ea`, `dedf3f28`, `77126c23` |
| Groq GPT-OSS 120B, thêm hai cụm xã giao | 0/15 | 5/5 | 1/5 | `88ecc624`, `14da62f5`, `1090d11c`, `593b5433` |
| Groq GPT-OSS 120B, thêm cả “git diff” và “stage” | 0/15 | 5/5 | 2/5 | `18986cf0`, `b8a9f0e0`, `01c34fba`, `5d91d6e0` |
| Qwen2.5 3B cục bộ, hai cụm xã giao | 2/15 | 5/5 | 4/5 | `15860344`, `163c823c`, `a6241aa8`, `b54e1502` |
| Groq GPT-OSS 20B, hai cụm xã giao | 15/15 | 5/5 | 4/5 | `01cc7661`, `0b325ef9`, `a0245112`, `87c5daac` |

Groq trả HTTP 429 với thông báo đã dùng gần hết hạn mức 200.000 token/ngày của GPT-OSS 120B. Ví dụ ở phiên `646ff7ea`, transcript câu 6 có đủ “đã đưa vào staging trước lúc commit” nhưng API lỗi, bot chỉ nói chưa xác minh được. Phiên `88ecc624` còn có lượt STT không chốt đủ câu. Vì vậy 20/20 ở mục 6 là kết quả đã đo của bản trước, chưa tái lập được trên GPT-OSS 120B trong điều kiện lần kiểm tra này. Bản sửa bổ sung thông báo riêng khi gặp 429 và có test cho trường hợp này.

Với câu đối chứng “Lệnh git diff staged em biết rồi. Giờ muốn xem riêng phần chưa stage”, phiên `0695d7d6` nhận thành “Lệnh LFS say… phần chưa say” và bot từ chối nhầm. Cùng phiên đó, yêu cầu chuyển sang **nhánh đã tồn tại** sau khi nhắc tới tạo nhánh được trả lời đúng bằng `git switch`. Test hồi quy tách riêng hai trường hợp đính chính với transcript rõ.

Qwen2.5 3B dùng llama.cpp trên máy Windows với cùng Deepgram và Piper. Ở bộ chính, 9/20 lượt có âm đáp trong giới hạn 25 giây, trung bình 2.571 s trên 9 lượt đó. 11/20 lượt vượt thời gian chờ. Kết quả này chỉ mô tả cấu hình và máy đã chạy.

Chạy lại phần xác minh FAQ trên transcript đã lưu của mục 6, cung cấp đúng nhãn chủ đề để kiểm tra riêng bước này. Kết quả khớp lời đáp đã ghi ở 20/20 câu chính và 5/5 câu holdout. Đây là phép thử offline có sẵn nhãn, không đo lại STT, quyết định chọn chủ đề của LLM, TTS hay WebRTC. Các lượt phát lại và đối chiếu số liệu được thực hiện trực tiếp từ log và transcript của phiên thử.

**Phương án GPT-OSS 20B.** Có âm đáp ở 20/20 lượt bộ chính, trung bình 2.083 s trên các lượt có âm. Phiên phụ `8d11f13a` trả lời được câu cảm ơn, câu hỏi về thay đổi đã chuẩn bị và câu chuyển sang nhánh có sẵn. Câu holdout 24 được STT ghi thành “CGing và Mi hiện tại”, dẫn tới từ chối nhầm.
