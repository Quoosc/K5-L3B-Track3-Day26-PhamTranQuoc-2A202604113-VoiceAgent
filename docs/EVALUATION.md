# Đánh giá Bạn học Git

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
