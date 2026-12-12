# FAQ Git cơ bản

Tài liệu cho người mới dùng Git qua dòng lệnh. [Kiến trúc và nguồn tham chiếu](../ARCHITECTURE.md#1-tổng-quan).

## Khởi tạo kho Git trong thư mục hiện có?

<!-- aliases: tạo repo mới ngay trong thư mục | thư mục có sẵn bắt đầu repo | git init -->
Trong thư mục dự án, chạy `git init` để tạo kho Git cục bộ. Lệnh này chưa đưa các tệp vào commit.

## Sao chép một kho Git bằng clone?

<!-- aliases: lấy một bản sao repo về máy từ URL | chép nguyên repository về máy | người khác đưa địa chỉ để mình lấy bản sao về máy | git clone -->
Chạy `git clone <URL>` để sao chép kho từ địa chỉ được cung cấp. Theo mặc định, bản sao đặt tên remote là `origin`.

## Kiểm tra trạng thái tệp với status?

<!-- aliases: coi file nào đã stage và file chưa được theo dõi | kiểm tra trạng thái staging | git status -->
Chạy `git status` để xem nhánh hiện tại, thay đổi đã đưa vào staging, thay đổi chưa stage và tệp Git chưa theo dõi.

## Đưa một tệp vào staging bằng add?

<!-- aliases: chuẩn bị một file cho lần lưu kế tiếp | stage tệp riêng lẻ | git add -->
Chạy `git add <tệp>` để đưa nội dung hiện tại của tệp vào staging. Nếu sửa tệp thêm lần nữa, hãy chạy lại `git add` để stage phiên bản mới.

## Xem khác biệt của thay đổi chưa stage?

<!-- aliases: xem những dòng vừa sửa mà chưa đưa vào staging | so nội dung chưa stage | git diff -->
Chạy `git diff` để so sánh nội dung tệp đã được Git theo dõi trong thư mục làm việc với staging. Lệnh không liệt kê nội dung của tệp chưa được theo dõi.

## Xem khác biệt đã stage trước khi lưu?

<!-- aliases: rà phần đã đưa vào staging trước lúc commit | so phần đã stage với commit hiện tại | xem những thay đổi đã chuẩn bị để lưu | git diff staged -->
Chạy `git diff --staged` để xem khác biệt giữa staging và commit hiện tại. Đây là cách xem nội dung đã chuẩn bị cho commit tiếp theo.

## Ghi một commit kèm thông điệp?

<!-- aliases: lưu nội dung trong staging thành commit với lời nhắn | tạo commit viết lời nhắn | git commit -->
Chạy `git commit -m "thông điệp"` để lưu nội dung đã stage thành một commit. Thông điệp nên mô tả thay đổi vừa lưu.

## Đọc lịch sử commit ở dạng mỗi commit một dòng?

<!-- aliases: lịch sử rút gọn | mỗi commit một dòng | git log oneline -->
Chạy `git log --oneline` để xem lịch sử với mã commit rút gọn và tiêu đề của từng commit trên một dòng.

## Xem nội dung một commit theo mã?

<!-- aliases: có mã commit cũ muốn thấy nó sửa gì | coi thay đổi trong một commit cụ thể | git show -->
Chạy `git show <mã-commit>` để xem thông tin commit và bản thay đổi mà commit đó ghi lại.

## Liệt kê các nhánh cục bộ?

<!-- aliases: xem danh sách nhánh trên máy và nhánh đang đứng | kể tên nhánh local | git branch -->
Chạy `git branch` để liệt kê các nhánh cục bộ. Dấu sao đánh dấu nhánh đang được sử dụng, nếu có.

## Tạo nhánh mới và chuyển sang nhánh đó?

<!-- aliases: mở nhánh riêng mới làm thử và sang luôn | tạo rồi chuyển sang nhánh mới | git switch c -->
Chạy `git switch -c <tên-nhánh>` để tạo nhánh từ vị trí hiện tại và chuyển sang nhánh vừa tạo.

## Chuyển sang một nhánh đã có sẵn?

<!-- aliases: qua nhánh đã tồn tại | đổi qua nhánh hiện hữu | git switch -->
Chạy `git switch <tên-nhánh>` để chuyển sang một nhánh cục bộ có sẵn. Nếu thay đổi đang làm sẽ bị ghi đè, Git sẽ dừng và báo lỗi.

## Xem remote và địa chỉ tải lên tải xuống?

<!-- aliases: đường dẫn lấy và gửi của từng remote | địa chỉ fetch và push của remote | git remote v -->
Chạy `git remote -v` để xem tên và địa chỉ remote. Git ghi rõ URL dùng cho thao tác fetch và URL dùng cho push.

## Tải cập nhật remote mà chưa tích hợp vào nhánh đang làm?

<!-- aliases: lấy cập nhật từ origin về khoan đưa vào nhánh hiện tại | tải thay đổi mà chưa hợp nhất | git fetch -->
Chạy `git fetch origin` để tải đối tượng và cập nhật các nhánh theo dõi remote theo cấu hình. Lệnh này chưa tích hợp thay đổi vào nhánh đang làm.

## Gửi commit lên remote và đặt nhánh upstream?

<!-- aliases: đẩy nhánh lên origin lần đầu và đặt nhánh theo dõi | đẩy kèm upstream | git push u -->
Chạy `git push -u origin <tên-nhánh>` để gửi nhánh cục bộ lên `origin`. Khi push thành công hoặc nhánh đã đồng bộ, `-u` đặt quan hệ theo dõi với nhánh từ xa.
