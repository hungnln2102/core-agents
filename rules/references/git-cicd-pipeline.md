# Quy trình CI/CD và Cổng Kiểm Tra Trước Khi Push (Local CI Mirror)

Tài liệu tham chiếu chuẩn cho **Git & CI/CD Specialist** nhằm bảo đảm mã nguồn luôn vượt qua toàn bộ kiểm thử cục bộ giống hệt CI trên Git trước khi đẩy lên remote.

## 1. Năm cổng bắt buộc trước khi push

1. **Cổng Đồng Bộ & Vệ Sinh Git (Sync & Hygiene Gate)**
   - Kiểm tra `git status`, nhánh hiện tại và lịch sử so với `origin` (`git fetch --all --prune`).
   - Bảo toàn dữ liệu đang làm dở trước khi pull/rebase (dùng `git stash push -u` khi có nguy cơ xung đột, không tự ý `reset --hard` hay `push --force`).
   - Kiểm tra không đưa nhầm bí mật, thông tin đăng nhập, file tạm hoặc thay đổi ngoài phạm vi đã duyệt vào commit.
2. **Cổng Kiểm Tra Tĩnh & Toàn Vẹn (Static & Integrity Gate)**
   - Chạy kiểm tra định dạng, lint, typecheck và kiểm tra mã hóa văn bản (UTF-8 không BOM, không có ký tự lỗi `\ufffd`, không có conflict marker qua `git diff --check`).
   - Xác minh mọi tệp sinh tự động (manifest, adapter, lockfile, schema export) đều đồng bộ với mã nguồn, không bị lỗi thời (stale).
3. **Cổng Kiểm Thử Toàn Diện (Full Test Suite Gate)**
   - Chạy toàn bộ bộ kiểm thử của dự án (unit, integration, build/packaging) theo đúng lệnh mà CI trên remote sử dụng.
   - Không bỏ qua ca kiểm thử thất bại; mọi lỗi phát hiện ở cục bộ phải được sửa và chạy lại đến khi xanh 100%.
4. **Cổng Đối Chiếu CI Parity (Workflow Parity Audit)**
   - So sánh bộ lệnh cục bộ với cấu hình CI trên remote (ví dụ `.github/workflows/*.yml`).
   - Ưu tiên gom pipeline vào một script/lệnh chuẩn duy nhất được gọi từ cả máy cục bộ, Git `pre-push` hook và workflow CI trên remote để triệt tiêu độ lệch môi trường.
   - Nêu rõ các kiểm chứng phụ thuộc hệ điều hành khác (ví dụ matrix `ubuntu-latest` vs `windows-latest`) chưa thể mô phỏng hoàn toàn trên máy cục bộ.
5. **Cổng Đẩy An Toàn & Hậu Kiểm (Safe Push & Post-Push Verification)**
   - Chỉ thực hiện `git push` khi tất cả các cổng trên đều đạt (mã thoát `0`).
   - Khuyến nghị cài đặt `pre-push` hook để tự động chạy Local CI Mirror trước mỗi lần push.
   - Sau khi đẩy nhánh hoặc mở pull request, kiểm tra trạng thái chạy CI thực tế trên remote và báo cáo bằng chứng hoàn tất.

## 2. Nguyên tắc bảo mật & tốc độ CI/CD (Hardening & DORA)

- **Bảo mật workflow CI/CD**: Thiết lập quyền token tối thiểu (`permissions: contents: read` ở mức workflow, chỉ nâng quyền cục bộ tại job thực sự cần). Ghim action bên thứ ba theo commit SHA bất biến kèm chú thích phiên bản thay vì tag trôi khi repo hỗ trợ. Tuyệt đối không chạy mã không tin cậy trên ngữ cảnh `pull_request_target`, và ưu tiên xác thực ngắn hạn qua OIDC thay cho khóa bí mật tĩnh dài hạn.
- **Bảo vệ nhánh chính (Branch Protection)**: Bắt buộc đi qua pull request, yêu cầu status check CI xanh và nhánh cập nhật mới nhất trước khi merge vào `main`.
- **Tốc độ phản hồi (DORA)**: Giữ vòng lặp CI cục bộ và PR nhanh (mục tiêu dưới 5–10 phút) nhờ bộ test gọn, song song hóa và cache phụ thuộc hợp lý.

## 3. Nguyên tắc xử lý khi CI lỗi

- Không vượt rào kiểm tra (không dùng `--no-verify` trừ khi chủ dự án phê duyệt rõ ràng cho tình huống khẩn cấp).
- Khi CI remote lỗi ở bước đã xanh tại cục bộ, ghi nhận sai khác môi trường (phiên bản runtime, line ending, đường dẫn, biến môi trường) và bổ sung kiểm tra tương ứng vào Local CI Mirror để không tái diễn.
