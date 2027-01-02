# Core Agents

Bộ cấu hình gồm một Hiến pháp chung và tám Hiến pháp vai trò. Năng lực chuyên môn nằm trong cấu hình agent. Repo ứng dụng cung cấp stack, cấu trúc, lệnh kiểm thử và quy tắc nghiệp vụ qua `AGENTS.md`.

## Cấu trúc

- [Hiến pháp chung](rules/AGENTS.md) quy định quyền hạn, phê duyệt và kiểm chứng.
- [Hiến pháp vai trò](rules/roles/) quy định trách nhiệm, điều kiện áp dụng năng lực và điểm bàn giao.
- [Hướng dẫn giao dịch](rules/references/acid-transactions.md) là nguồn dùng chung cho Backend và Finance.
- [Quy chuẩn mô tả luồng nghiệp vụ vận hành Backend kèm ví dụ](rules/references/backend-business-flow.md) là nguồn chuẩn cho Backend Specialist khi trình bày luồng nghiệp vụ vận hành.
- [Chuẩn thiết kế UX/UI Pro Craft](rules/references/ui-ux-pro-craft.md) là nguồn chuẩn giao diện cho Frontend Lead.
- [Danh mục kiểm toán bảo mật](rules/references/security-checklist.md) là nguồn chuẩn rà soát phòng thủ cho Security Auditor.
- [Quy trình CI/CD và Cổng Pre-Push](rules/references/git-cicd-pipeline.md) là nguồn chuẩn vận hành Git và kiểm thử CI/CD cho Git & CI/CD Specialist.
- [Đặc tả và hướng dẫn chuyển đổi](docs/agent-constitutions-spec.md) đối chiếu các skill cũ với năng lực tương ứng.
- [Cấu hình Codex](agents/) được sinh từ Hiến pháp. Sửa nguồn Markdown rồi sinh lại bằng [scripts/agents.py](scripts/agents.py).

## 8 Phòng ban & Bộ Profile theo loại dự án

| Phòng ban | ID cấu hình | Trách nhiệm chính |
| :--- | :--- | :--- |
| **Orchestrator** | `orchestrator-agent` | Điều phối phạm vi, phê duyệt đề xuất, ADR & nghiệm thu. |
| **Lead Planner** | `lead-planner-agent` | Khảo sát, đặc tả Gherkin khai báo, NFR & lập kế hoạch. |
| **Git & CI/CD** | `git-cicd-specialist-agent` | Quản trị pull/push Git, Local CI Mirror & cổng Pre-Push. |
| **Frontend Lead** | `frontend-lead-agent` | Thiết kế giao diện UX/UI Pro Craft, Core Web Vitals & WCAG 2.2 AA. |
| **Backend Specialist** | `backend-specialist-agent` | API, dữ liệu, schema SSOT, ACID, resilience & observability. |
| **QA Automation** | `qa-automation-agent` | Test Pyramid, Contract testing, chống flaky & hồi quy. |
| **Security Auditor** | `security-auditor-agent` | OWASP ASVS L1/L2, kiểm toán bảo mật, SCA & Reuse Audit. |
| **Finance Specialist** | `finance-specialist-agent` | Sổ cái bất biến, kế toán kép, đối soát 3 chiều & idempotency. |

**Phân tầng theo loại dự án** *(chỉ hiển thị phòng ban phù hợp, người dùng tự chọn đúng những phòng ban mình cần — không ép cài hết)*:

| Profile | Loại dự án | Phòng ban khả dụng |
| :--- | :--- | :--- |
| **`web`** | Website, Dashboard, Portal, SaaS | Đủ cả 8 phòng ban (Nhóm Lõi + 5 chuyên môn Web/Finance). |
| **`apps`** | Ứng dụng Mobile / Desktop | Nhóm Lõi + Frontend, Backend, QA, Security. |
| **`tool`** | CLI, Script, Crawler, Automation | Nhóm Lõi + Backend, QA, Frontend *(tùy chọn nếu có GUI)*. |
| **`game`** | Unity, Cocos, Godot, HTML5 | Nhóm Lõi + Frontend, Backend, QA. |
| **`all`** | Tùy chọn tự do | Hiển thị toàn bộ 8 phòng ban. |

## Cài đặt CLI 1 lần & Cài theo từng dự án (Khuyên dùng)

Cài đặt CLI `core-agents` một lần duy nhất trên máy (Python 3.11+, không phụ thuộc thư viện ngoài):

```sh
# Cài trực tiếp từ GitHub:
pip install git+https://github.com/hungnln2102/core-agents.git

# Hoặc cài từ thư mục clone cục bộ (chế độ editable):
pip install -e .
```

Sau đó vào thư mục **bất kỳ dự án nào** (Web, Apps, Tool, Game) và chạy:

```sh
# Chế độ tương tác: hỏi loại dự án -> lọc danh sách -> tự chọn phòng ban cần dùng
core-agents init

# Hoặc cài nhanh không tương tác (ví dụ trọn bộ 8 phòng ban cho Web):
core-agents init --profile web --all --yes
core-agents init --profile tool --roles orchestrator,backend-specialist,qa-automation --yes
```

- Terminal sẽ hỏi loại dự án (`Web`, `Apps`, `Tool`, `Game`, `All`), lọc đúng các phòng ban phù hợp và để bạn tự chọn những phòng ban thực sự cần (không ép cài toàn bộ).
- Tự tạo `.core-agents.json` lưu danh sách phòng ban đã chọn và tạo file mẫu `AGENTS.md` (nếu dự án chưa có) kèm bảng phân công phòng ban.
- **Ưu tiên dự án:** Mọi quy tắc riêng ghi trong `AGENTS.md` của dự án **luôn ưu tiên cao hơn** Core Agents và có hiệu lực ngay khi sửa (không cần chạy `update`).
- Chỉ khi repo `core-agents` trên Git có bản nâng cấp mới, đứng tại dự án chạy:

```sh
core-agents update --pull
# Hoặc cập nhật hàng loạt nhiều dự án trong cùng thư mục:
core-agents update-all . --pull
# Xem trạng thái đồng bộ của dự án:
core-agents status
```

## Cài đặt toàn cục cho Codex (đủ cả 8 phòng ban)

Clone repo vào thư mục anh chọn, rồi chạy từ thư mục gốc của repo với Python 3.11 trở lên.

```sh
python scripts/agents.py check
python scripts/agents.py install
```

Installer dùng thư mục `agents` trong `CODEX_HOME` hoặc trong thư mục cấu hình Codex mặc định. Có thể chỉ định đích bằng `--directory`. Installer giữ các agent khác và báo nếu gặp file cùng tên chưa được quản lý bởi bộ cài này. Nếu từng dùng junction tới checkout, hãy chuyển sang thư mục agents thông thường, hoặc cập nhật checkout đang được junction trỏ tới. Với file cũ cùng tên, lưu bản sao và xóa hoặc chuyển file cũ ra ngoài thư mục agents trước khi cài. Mở phiên mới để danh mục nhận cấu hình đã cài.

Cài TOML để đăng ký agent. Manifest marketplace giữ định danh plugin cho người đang dùng bản cũ. Có thể tắt plugin cũ trong Codex để bỏ catalog skill còn lưu trong cache.

## Dùng trên runtime khác

Manifest gốc giữ định danh plugin. Để chuyển cấu hình sang runtime khác, dùng Hiến pháp chung, Hiến pháp của vai trò và `AGENTS.md` của repo làm đầu vào cho cơ chế chỉ dẫn tương ứng. Với Backend và Finance, nạp thêm tài liệu giao dịch. Thư mục `rules/roles/` là nguồn tài liệu. Mức hỗ trợ tự nạp phụ thuộc runtime và cần kiểm chứng trước khi dùng.

## Thay đổi và phát hành

Chạy bộ **Local CI Mirror** (khớp 100% với GitHub Actions tại [.github/workflows/validate.yml](.github/workflows/validate.yml)):

```sh
python scripts/agents.py build
python scripts/ci.py
```

Để tự động chạy toàn bộ cổng kiểm thử trước mỗi lần `git push`, cài đặt hook `pre-push`:

```sh
python scripts/ci.py install-hook
```

Một năng lực mới phải có vai trò chủ trì, điều kiện áp dụng và một nguồn hướng dẫn. Thay đổi Hiến pháp hoặc cấu hình agent đi qua nhánh và pull request. Sau khi hợp nhất phiên bản đã duyệt, chạy lại installer rồi mở phiên mới. Có thể quay lại phiên bản đã kiểm chứng bằng cách cài lại từ checkout của phiên bản đó.
