"""Interactive tiered project installer, manifest manager, and per-project updater."""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import subprocess
import sys
from typing import Callable, TextIO

MANIFEST_NAME = ".core-agents.json"
DEFAULT_TARGET_SUBDIR = Path(".codex") / "agents"


@dataclass(frozen=True)
class RoleMeta:
    role_id: str
    title: str
    group: str  # "core" or "domain"
    summary: str
    routing_trigger: str


ROLE_CATALOG: dict[str, RoleMeta] = {
    "orchestrator": RoleMeta(
        role_id="orchestrator",
        title="Orchestrator",
        group="core",
        summary="Điều phối chung, phê duyệt & nghiệm thu",
        routing_trigger="Điều phối phạm vi, duyệt đề xuất, phân công & nghiệm thu",
    ),
    "lead-planner": RoleMeta(
        role_id="lead-planner",
        title="Lead Planner",
        group="core",
        summary="Khảo sát, đặc tả Gherkin & lập kế hoạch",
        routing_trigger="Khảo sát yêu cầu, viết đặc tả Gherkin & lập kế hoạch kỹ thuật",
    ),
    "git-cicd-specialist": RoleMeta(
        role_id="git-cicd-specialist",
        title="Git & CI/CD",
        group="core",
        summary="Quản trị pull/push Git & kiểm thử CI/CD trước khi đẩy mã",
        routing_trigger="Pull/push Git, đồng bộ nhánh & chạy cổng kiểm thử CI/CD trước khi đẩy mã",
    ),
    "frontend-lead": RoleMeta(
        role_id="frontend-lead",
        title="Frontend Lead",
        group="domain",
        summary="Thiết kế giao diện & UX/UI (Web, Apps, Tools, Game UI)",
        routing_trigger="Thiết kế giao diện, UX/UI, khả năng tiếp cận & hiệu năng hiển thị",
    ),
    "backend-specialist": RoleMeta(
        role_id="backend-specialist",
        title="Backend Specialist",
        group="domain",
        summary="API, dữ liệu, logic lõi & tích hợp tự động hóa",
        routing_trigger="API, cơ sở dữ liệu, logic xử lý lõi, CLI & tích hợp hệ thống",
    ),
    "qa-automation": RoleMeta(
        role_id="qa-automation",
        title="QA Automation",
        group="domain",
        summary="Kiểm thử tự động & chống hồi quy",
        routing_trigger="Thiết kế ca kiểm thử, tự động hóa test & xác minh hồi quy",
    ),
    "security-auditor": RoleMeta(
        role_id="security-auditor",
        title="Security Auditor",
        group="domain",
        summary="Bảo mật, phân quyền & kiểm toán mã nguồn",
        routing_trigger="Rà soát bảo mật, phân quyền, bí mật, PII & tái sử dụng mã nguồn",
    ),
    "finance-specialist": RoleMeta(
        role_id="finance-specialist",
        title="Finance Specialist",
        group="domain",
        summary="Dòng tiền, sổ cái, đối soát & thanh toán",
        routing_trigger="Giao dịch tiền, sổ cái, đối soát, công nợ & báo cáo tài chính",
    ),
}


@dataclass(frozen=True)
class ProjectProfile:
    key: str
    label: str
    description: str
    roles: tuple[str, ...]


PROFILES: dict[str, ProjectProfile] = {
    "web": ProjectProfile(
        key="web",
        label="Web",
        description="Website, Dashboard, Portal, SaaS",
        roles=(
            "orchestrator",
            "lead-planner",
            "git-cicd-specialist",
            "frontend-lead",
            "backend-specialist",
            "qa-automation",
            "security-auditor",
            "finance-specialist",
        ),
    ),
    "apps": ProjectProfile(
        key="apps",
        label="Apps",
        description="Ứng dụng Mobile / Desktop",
        roles=(
            "orchestrator",
            "lead-planner",
            "git-cicd-specialist",
            "frontend-lead",
            "backend-specialist",
            "qa-automation",
            "security-auditor",
        ),
    ),
    "tool": ProjectProfile(
        key="tool",
        label="Tool",
        description="CLI, Script, Crawler, Automation",
        roles=(
            "orchestrator",
            "lead-planner",
            "git-cicd-specialist",
            "backend-specialist",
            "qa-automation",
            "frontend-lead",
        ),
    ),
    "game": ProjectProfile(
        key="game",
        label="Game",
        description="Unity, Cocos, Godot, HTML5",
        roles=(
            "orchestrator",
            "lead-planner",
            "git-cicd-specialist",
            "frontend-lead",
            "backend-specialist",
            "qa-automation",
        ),
    ),
    "all": ProjectProfile(
        key="all",
        label="All",
        description="Hiển thị toàn bộ 8 phòng ban",
        roles=tuple(ROLE_CATALOG.keys()),
    ),
}


def parse_selection(raw: str, available: list[str]) -> list[str]:
    text = raw.strip().lower()
    if not text:
        raise ValueError("Chưa chọn phòng ban nào. Hãy nhập số (vd: 1,4,5) hoặc 'all'.")
    if text == "all":
        return list(available)
    selected: list[str] = []
    seen: set[str] = set()
    for token in text.replace(" ", ",").split(","):
        if not token:
            continue
        if not token.isdigit():
            raise ValueError(f"Lựa chọn không hợp lệ: '{token}'. Hãy nhập số từ 1 đến {len(available)} hoặc 'all'.")
        idx = int(token)
        if idx < 1 or idx > len(available):
            raise ValueError(f"Số {idx} nằm ngoài phạm vi 1..{len(available)}.")
        role_id = available[idx - 1]
        if role_id not in seen:
            selected.append(role_id)
            seen.add(role_id)
    if not selected:
        raise ValueError("Chưa chọn phòng ban nào.")
    return selected


def render_project_agents_md(project_name: str, profile_label: str, roles: list[str]) -> str:
    rows = [
        f"| {ROLE_CATALOG[role].routing_trigger} | `{role}-agent` |"
        for role in roles
        if role in ROLE_CATALOG
    ]
    table = "\n".join(rows)
    return (
        f"# Quy tắc dự án ({project_name})\n\n"
        "> **Nguyên tắc ưu tiên:** Mọi quy tắc và hiến pháp riêng ghi trong file này "
        "**luôn ưu tiên cao hơn** quy tắc mặc định của Core Agents. Sửa file này có hiệu lực ngay, "
        "không cần chạy `core-agents update` (chỉ chạy `core-agents update` khi repo `core-agents` "
        "trên Git có bản cập nhật mới hoặc khi muốn thêm/bớt phòng ban).\n\n"
        "## 1. Phân công phòng ban (Cái gì gọi phòng ban nào)\n\n"
        "| Nhu cầu / Tác vụ | Phòng ban phụ trách |\n"
        "| :--- | :--- |\n"
        f"{table}\n\n"
        "## 2. Thông tin kỹ thuật dự án\n\n"
        f"- **Loại dự án:** {profile_label}\n"
        "- **Stack & Điểm vào:** *(tự bổ sung)*\n"
        "- **Lệnh Pre-Push CI (khớp `.github/workflows`):** *(tự bổ sung lệnh chạy full validate/test/lint bắt buộc trước mọi `git push`)*\n"
        "- **Luồng bàn giao bắt buộc trước khi push:** `Phòng ban chuyên môn → QA/Kiểm chứng → Git & CI/CD Specialist (Local CI Mirror xanh 100%) → git push`\n\n"
        "## 3. Hiến pháp & Quy tắc riêng của dự án\n\n"
        "- *(Ghi thêm mọi quy tắc nghiệp vụ, quy ước code hoặc ràng buộc riêng của dự án tại đây — "
        "luôn ưu tiên hơn Core Agents)*\n"
    )


def sync_project_agents(
    all_configs: dict[str, str],
    roles: list[str],
    target_dir: Path,
    *,
    root: Path,
    managed_header: str,
    read_fn: Callable[[Path], str],
    write_fn: Callable[[Path, str], None],
    install_fn: Callable[[dict[str, str], Path], int],
) -> tuple[int, int]:
    selected_configs = {f"{role}-agent.toml": all_configs[f"{role}-agent.toml"] for role in roles}
    updated = install_fn(selected_configs, target_dir)
    removed = 0
    if target_dir.is_dir():
        for existing in sorted(target_dir.glob("*-agent.toml")):
            if existing.name in selected_configs or existing.is_symlink():
                continue
            try:
                if read_fn(existing).startswith(managed_header):
                    existing.unlink()
                    removed += 1
            except (OSError, ValueError):
                continue
    return updated, removed


def write_manifest(project_dir: Path, profile_key: str, roles: list[str], directory_rel: str) -> Path:
    manifest_path = project_dir / MANIFEST_NAME
    payload = {
        "profile": profile_key,
        "roles": roles,
        "directory": directory_rel,
    }
    manifest_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return manifest_path


def load_manifest(project_dir: Path) -> dict[str, object]:
    manifest_path = project_dir / MANIFEST_NAME
    if not manifest_path.exists():
        raise ValueError(f"Không tìm thấy {MANIFEST_NAME} trong {project_dir}. Hãy chạy 'core-agents init' trước.")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    roles = data.get("roles")
    if not isinstance(roles, list) or not roles or any(r not in ROLE_CATALOG for r in roles):
        raise ValueError(f"Danh sách roles trong {manifest_path} không hợp lệ.")
    return data


def pull_core_repo(root: Path) -> str:
    if not (root / ".git").exists():
        raise ValueError(f"Không tìm thấy kho Git tại {root} để --pull.")
    status = subprocess.run(["git", "-C", str(root), "status", "--porcelain"], capture_output=True, text=True)
    if status.returncode != 0:
        raise ValueError(status.stderr.strip() or "Không thể kiểm tra git status của core-agents.")
    if status.stdout.strip():
        raise ValueError("Repo core-agents đang có thay đổi chưa commit; hãy xử lý trước khi dùng --pull.")
    pull = subprocess.run(["git", "-C", str(root), "pull", "--ff-only"], capture_output=True, text=True)
    if pull.returncode != 0:
        raise ValueError(pull.stderr.strip() or "git pull --ff-only thất bại.")
    return pull.stdout.strip() or "Already up to date."


def interactive_init(
    project_dir: Path,
    *,
    profile_arg: str | None,
    roles_arg: str | None,
    directory_arg: Path | None,
    select_all: bool,
    assume_yes: bool,
    stdin: TextIO = sys.stdin,
    stdout: TextIO = sys.stdout,
) -> tuple[str, list[str], Path, str]:
    profile_list = list(PROFILES.values())
    if profile_arg:
        key = profile_arg.strip().lower()
        if key not in PROFILES:
            raise ValueError(f"Profile không hợp lệ: {profile_arg}. Chọn một trong: {', '.join(PROFILES)}")
        profile = PROFILES[key]
    elif assume_yes:
        profile = PROFILES["all"]
    else:
        stdout.write(
            "\n============================================================\n"
            "  CORE AGENTS — Cài đặt phòng ban theo dự án\n"
            f"  Thư mục dự án: {project_dir}\n"
            "============================================================\n\n"
            "? Đây là dự án gì?\n"
        )
        for idx, item in enumerate(profile_list, start=1):
            stdout.write(f"  {idx}. {item.label:<5} — {item.description}\n")
        stdout.write(f"\nChọn loại dự án [1-{len(profile_list)}]: ")
        stdout.flush()
        choice = stdin.readline().strip()
        if not choice.isdigit() or not (1 <= int(choice) <= len(profile_list)):
            raise ValueError(f"Lựa chọn loại dự án không hợp lệ: '{choice}'.")
        profile = profile_list[int(choice) - 1]

    available = list(profile.roles)
    if roles_arg:
        requested = [r.strip() for r in roles_arg.split(",") if r.strip()]
        invalid = [r for r in requested if r not in ROLE_CATALOG]
        if invalid:
            raise ValueError(f"Phòng ban không tồn tại: {', '.join(invalid)}")
        roles = list(dict.fromkeys(requested))
    elif select_all:
        roles = available
    elif assume_yes:
        roles = available
    else:
        stdout.write(
            "\n------------------------------------------------------------\n"
            f"  Phòng ban khả dụng cho dự án [{profile.label}]\n"
            "  (Chỉ chọn những phòng ban bạn thực sự cần — không bắt buộc cài hết)\n"
            "------------------------------------------------------------\n"
        )
        core_items = [(i, r) for i, r in enumerate(available, start=1) if ROLE_CATALOG[r].group == "core"]
        domain_items = [(i, r) for i, r in enumerate(available, start=1) if ROLE_CATALOG[r].group != "core"]
        if core_items:
            stdout.write("  [Nhóm Lõi]\n")
            for idx, r in core_items:
                meta = ROLE_CATALOG[r]
                stdout.write(f"    {idx}. {meta.title:<20} — {meta.summary}\n")
        if domain_items:
            stdout.write(f"\n  [Nhóm Chuyên môn {profile.label}]\n")
            for idx, r in domain_items:
                meta = ROLE_CATALOG[r]
                stdout.write(f"    {idx}. {meta.title:<20} — {meta.summary}\n")
        stdout.write("\nNhập số phòng ban muốn cài (vd: 1,4,5 hoặc all): ")
        stdout.flush()
        roles = parse_selection(stdin.readline(), available)

    if directory_arg is not None:
        target_dir = directory_arg if directory_arg.is_absolute() else (project_dir / directory_arg)
        directory_rel = str(directory_arg).replace("\\", "/")
    elif assume_yes:
        target_dir = project_dir / DEFAULT_TARGET_SUBDIR
        directory_rel = DEFAULT_TARGET_SUBDIR.as_posix()
    else:
        default_rel = DEFAULT_TARGET_SUBDIR.as_posix()
        stdout.write(f"\n? Thư mục lưu cấu hình agent [mặc định: {default_rel}]: ")
        stdout.flush()
        entered = stdin.readline().strip()
        if entered:
            p = Path(entered)
            target_dir = p if p.is_absolute() else (project_dir / p)
            directory_rel = entered.replace("\\", "/")
        else:
            target_dir = project_dir / DEFAULT_TARGET_SUBDIR
            directory_rel = default_rel

    return profile.key, roles, target_dir, directory_rel
