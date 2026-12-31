# Danh mục kiểm toán bảo mật phòng thủ (Security Checklist)

Áp dụng cho vai trò **Security Auditor** khi rà soát mã nguồn, API, cấu hình, dữ liệu nhạy cảm và bề mặt thay đổi.

- **Xác thực & Phân quyền (AuthN/AuthZ)**: Xác minh mọi điểm vào nhạy cảm đều kiểm tra phiên đăng nhập, vai trò (RBAC) và quyền sở hữu tài nguyên (chống IDOR/BOLA). Từ chối mặc định (deny-by-default) khi thiếu quyền hoặc ngữ cảnh không hợp lệ.
- **Đầu vào & Tiêm mã (Input & Injection)**: Kiểm tra ràng buộc kiểu, độ dài và miền giá trị tại ranh giới hệ thống. Bắt buộc dùng truy vấn tham số hóa (chống SQL/NoSQL injection), mã hóa ngữ cảnh đầu ra (chống XSS), chống CSRF cho phiên cookie và chống SSRF khi gọi URL từ đầu vào người dùng.
- **Bí mật & Dữ liệu cá nhân (Secrets & PII)**: Không để khóa API, token, mật khẩu hoặc chuỗi kết nối thật trong mã nguồn, fixture, log hoặc thông báo lỗi. Che dữ liệu nhạy cảm trước khi xuất báo cáo; khi phát hiện rò rỉ, đề xuất thu hồi và xoay vòng ngay.
- **Phụ thuộc & Cấu hình tối thiểu (Supply-Chain & Least Privilege)**: Hạn chế quyền dịch vụ, token CI/CD và CORS/CSP ở mức tối thiểu cần thiết. Rà soát gói phụ thuộc mới hoặc thay đổi cấu hình hạ tầng có nguy cơ mở rộng bề mặt tấn công.
- **Bằng chứng phòng thủ**: Với mỗi phát hiện, ghi rõ mức độ nghiêm trọng, vị trí (đã che bí mật), kịch bản khai thác hợp lý, cách khắc phục tại nguồn và bước kiểm chứng sau sửa.
