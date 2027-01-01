# Quy chuẩn Mô tả Luồng Nghiệp vụ Backend kèm Ví dụ Thực tế

Áp dụng cho **Backend Specialist** khi đề xuất, thiết kế, chỉnh sửa hoặc giải thích bất kỳ luồng xử lý nghiệp vụ nào (API, dịch vụ nghiệp vụ, máy trạng thái, công thức tính toán, webhook, tác vụ nền hoặc đối soát).

## 1. Bốn nguyên tắc bắt buộc

- **Tách luồng nghiệp vụ khỏi chi tiết code**: Trước khi nêu tên endpoint, service, bảng cơ sở dữ liệu, truy vấn SQL hay hàng đợi, trình bày luồng xử lý bằng ngôn ngữ miền/nghiệp vụ thuần túy để người dùng không đọc code vẫn kiểm tra được đúng logic.
- **Bắt buộc kèm ví dụ minh họa cụ thể (Concrete Walkthrough)**:
  - Mọi luồng nghiệp vụ mới hoặc thay đổi hành vi phải có ít nhất **1 ví dụ luồng chính (Happy Path)** sử dụng dữ liệu giả lập có con số, trạng thái và kết quả cụ thể.
  - Khi luồng có điều kiện từ chối, rẽ nhánh quan trọng, công thức tính toán phức tạp, cạnh tranh đồng thời hoặc gọi lặp (idempotency), bổ sung thêm **ít nhất 1 ví dụ nhánh lỗi / biên (Edge/Error Case)** để người dùng thấy rõ hệ thống xử lý thế nào khi có sự cố.
- **Trình bày theo khuôn mẫu 4 bước**:
  1. **Bối cảnh / Dữ liệu ban đầu**: Trạng thái và số liệu trước khi luồng chạy.
  2. **Hành động kích hoạt**: Ai hoặc sự kiện nào gửi yêu cầu gì.
  3. **Diễn biến từng bước**: Các bước kiểm tra điều kiện, tính toán, chuyển đổi trạng thái và tác động phụ (gắn kèm giá trị cụ thể ở từng bước).
  4. **Kết quả sau cùng**: Phản hồi người dùng nhận được, trạng thái dữ liệu mới và sự kiện/thông báo phát sinh.
- **Dữ liệu ví dụ an toàn và sát ngữ cảnh**: Chọn dữ liệu minh họa gần với nghiệp vụ thật của dự án để dễ đối chiếu, nhưng **tuyệt đối không đưa dữ liệu thật, thông tin cá nhân (PII) hay bí mật từ production** vào ví dụ.

## 2. Ví dụ mẫu chuẩn

### Luồng chính (Happy Path) — Xác nhận đơn hàng và giữ tồn kho

- **Bối cảnh ban đầu**: Sản phẩm `Áo khoác A` có tồn kho khả dụng = `10`, đơn giá = `250.000đ`.
- **Hành động kích hoạt**: Khách hàng gửi yêu cầu đặt `2` sản phẩm `Áo khoác A`.
- **Diễn biến từng bước**:
  1. Hệ thống kiểm tra tồn kho khả dụng (`10 >= 2`) → hợp lệ.
  2. Tính tổng tiền đơn hàng (`2 × 250.000đ = 500.000đ`) và tạo đơn `#DH-102` ở trạng thái `Chờ thanh toán`.
  3. Giữ chỗ `2` sản phẩm, cập nhật tồn kho khả dụng từ `10` xuống `8`.
- **Kết quả sau cùng**: Khách hàng nhận mã đơn `#DH-102`, số tiền `500.000đ` và hạn thanh toán `15 phút`; tồn kho khả dụng còn `8`.

### Nhánh lỗi / biên (Edge/Error Case) — Tồn kho không đủ hoặc gọi lặp

- **Tồn kho không đủ**: Tồn kho khả dụng chỉ còn `1` nhưng khách đặt `2` → Hệ thống dừng ở bước kiểm tra, từ chối tạo đơn, giữ nguyên tồn kho = `1` và trả thông báo rõ sản phẩm không đủ số lượng.
- **Gọi lặp (Idempotency)**: Yêu cầu thanh toán cho đơn `#DH-102` (đã chuyển sang `Đã thanh toán`) bị gửi lại lần 2 do lỗi mạng → Hệ thống nhận diện đơn đã hoàn tất, không trừ tiền hay trừ kho lần thứ hai và trả lại kết quả đã xác nhận trước đó.
