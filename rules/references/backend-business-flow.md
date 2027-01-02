# Quy chuẩn Mô tả Luồng Nghiệp vụ Vận hành cho Backend kèm Ví dụ Thực tế

Áp dụng cho **Backend Specialist** khi đề xuất, thiết kế, chỉnh sửa hoặc giải thích bất kỳ luồng xử lý nghiệp vụ nào (API, dịch vụ nghiệp vụ, máy trạng thái, công thức tính toán, đối soát tài chính, webhook hoặc tác vụ nền).

## 1. Bốn nguyên tắc bắt buộc

- **Viết theo chuẩn nghiệp vụ vận hành, cấm nghiệp vụ code**: Phần mô tả luồng nghiệp vụ phải đọc được như một **quy trình vận hành thực tế (SOP)** dành cho chủ dự án, kế toán, nhân viên vận hành hoặc khách hàng. **Phép thử bắt buộc**: nếu người không biết lập trình phải dừng lại hỏi một khái niệm kỹ thuật trong phần nghiệp vụ thì bản mô tả **chưa đạt** và phải viết lại.
- **Danh sách cấm tuyệt đối trong phần nghiệp vụ vận hành**: Không đưa tên bảng cơ sở dữ liệu, tên cột, biểu thức code (`!=`, `null`, `>=` theo tên trường), tên hàm/service/biến, tên ORM hay cơ chế giao dịch (`Knex`, `Transaction ACID`, `khóa dòng`, `rollback`, `outbox`), mã ID kỹ thuật nội bộ (`#1005`, `#78`) hoặc key định danh kỹ thuật (`fixed_cost_cash:1:2027-01`). Toàn bộ chi tiết kỹ thuật đó **chỉ được phép đặt ở phần Pre-Flight Check Kỹ thuật**.
- **Bắt buộc kèm ví dụ vận hành cụ thể (Concrete Walkthrough)**:
  - Mọi luồng nghiệp vụ mới hoặc thay đổi hành vi phải có ít nhất **1 ví dụ luồng chính (Happy Path)** với số liệu, tên tài khoản/chứng từ và trạng thái dễ hiểu ngoài đời thực.
  - Khi luồng có điều kiện từ chối, rẽ nhánh quan trọng, công thức tính toán phức tạp, chống trừ/ghi trùng (idempotency) hoặc cạnh tranh đồng thời, bổ sung thêm **ít nhất 1 ví dụ nhánh lỗi / biên (Edge/Error Case)** diễn đạt bằng kết quả vận hành thực tế.
- **Trình bày theo khuôn mẫu 4 phần & dữ liệu an toàn**:
  1. **Bối cảnh ban đầu**: Số dư, tồn kho hoặc trạng thái thực tế trước khi thao tác diễn ra.
  2. **Hành động kích hoạt**: Ai thực hiện việc gì ngoài đời thực.
  3. **Diễn biến vận hành từng bước**: Các bước kiểm tra, tính toán, khấu trừ, chuyển trạng thái bằng ngôn ngữ vận hành kèm số liệu cụ thể.
  4. **Kết quả vận hành sau cùng**: Số dư/trạng thái mới, chứng từ cập nhật và tác động (hoặc không tác động) sang các chỉ số liên quan.
  - Chỉ dùng dữ liệu minh họa giả lập sát ngữ cảnh dự án; **tuyệt đối không đưa dữ liệu thật, thông tin cá nhân (PII) hay bí mật từ production** vào ví dụ.

## 2. Đối chiếu SAI (Nghiệp vụ code) và ĐÚNG (Nghiệp vụ vận hành)

| Cách viết SAI (Nghiệp vụ code — CẤM ở bước nghiệp vụ) | Cách viết ĐÚNG (Nghiệp vụ vận hành — BẮT BUỘC) |
| --- | --- |
| Chỉ cộng ví có `account_scope != 'PERSONAL'`. | Tài sản của Shop chỉ tính tiền trong các quỹ kinh doanh đang hoạt động của cửa hàng, tách bạch hoàn toàn khỏi tiền cá nhân của chủ shop. |
| `debt_payment_logs #78` có `financial_account_id = null`. | Khoản Tiền Nhà tháng `01/2027` (`5.238.000 đ`) đã được ghi nhận thanh toán nhưng chưa gắn với nguồn tiền chi trả cụ thể. |
| Chạy 1 `Knex Transaction ACID`: khóa dòng `#78` & `#1005` → gọi `debitFinancialAccount` → ghi `financial_account_ledger` → ghi `personal_debit_transaction_logs`. | Khấu trừ đúng `5.238.000 đ` khỏi Ví Tiền Mặt cá nhân, gắn nguồn chi cho chứng từ Tiền Nhà *(hai bước luôn đi cùng nhau; nếu lỗi thì không đổi số dư lẫn chứng từ)* và lưu vào sổ lịch sử chi tiêu cá nhân. |

## 3. Ví dụ mẫu chuẩn

### Luồng chính (Happy Path) — Đối soát khoản chi Tiền Nhà từ Ví Tiền Mặt cá nhân

- **Bối cảnh ban đầu**: Ví Tiền Mặt cá nhân đang có `5.330.000 đ`. Khoản Tiền Nhà tháng `01/2027` (`5.238.000 đ`) đã được ghi nhận thanh toán vào ngày `01/01/2027` nhưng chưa chọn nguồn tiền chi trả nên số dư Ví Tiền Mặt chưa bị trừ.
- **Hành động kích hoạt**: Chủ shop thực hiện đối soát và xác nhận khoản Tiền Nhà tháng `01/2027` được chi từ Ví Tiền Mặt cá nhân.
- **Diễn biến vận hành**:
  1. Kiểm tra khoản Tiền Nhà tháng `01/2027` chưa gắn nguồn chi và Ví Tiền Mặt cá nhân đủ số dư (`5.330.000 đ` đủ trả `5.238.000 đ`).
  2. Khấu trừ `5.238.000 đ` từ Ví Tiền Mặt cá nhân và gắn nguồn chi cho khoản Tiền Nhà *(bảo đảm trừ tiền và cập nhật chứng từ diễn ra trọn vẹn cùng lúc)*.
  3. Giữ nguyên ngày thanh toán gốc `01/01/2027` và lưu bản ghi vào sổ lịch sử chi tiêu cá nhân để tiện đối chiếu.
- **Kết quả vận hành sau cùng**: Ví Tiền Mặt cá nhân giảm từ `5.330.000 đ` còn `92.000 đ`; khoản Tiền Nhà tháng `01/2027` đã rõ nguồn chi; **Tài Sản Ròng của Shop giữ nguyên không thay đổi** vì khoản chi lấy từ tiền cá nhân chứ không lấy từ quỹ kinh doanh.

### Nhánh lỗi / biên (Edge/Error Case) — Chạy đối soát lặp lại hoặc không đủ số dư

- **Chạy đối soát lặp lần 2**: Nếu thao tác đối soát vô tình chạy lại cho khoản Tiền Nhà tháng `01/2027` đã gắn nguồn chi Ví Tiền Mặt, hệ thống nhận diện khoản này đã đối soát xong nên bỏ qua an toàn, **không trừ tiền lần thứ hai**.
- **Số dư không đủ**: Nếu Ví Tiền Mặt cá nhân không đủ `5.238.000 đ`, hệ thống dừng đối soát, giữ nguyên số dư ví cùng trạng thái chứng từ và thông báo rõ lý do cho người vận hành.
