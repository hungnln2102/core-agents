"""Test tiered interactive project init, project AGENTS.md protection, and per-project updates."""
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("core_agents_cli", ROOT / "scripts/agents.py")
assert SPEC and SPEC.loader
agents = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = agents
SPEC.loader.exec_module(agents)


class ProfilesCliTests(unittest.TestCase):
    def test_tiered_profiles_filter_irrelevant_roles(self):
        profiles = agents._load_profiles()
        self.assertNotIn("finance-specialist", profiles.PROFILES["tool"].roles)
        self.assertNotIn("security-auditor", profiles.PROFILES["tool"].roles)
        self.assertNotIn("finance-specialist", profiles.PROFILES["game"].roles)
        self.assertIn("finance-specialist", profiles.PROFILES["web"].roles)
        self.assertEqual(set(profiles.PROFILES["all"].roles), set(agents.ROLES.keys()))

    def test_interactive_init_installs_only_selected_roles_and_creates_agents_md(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "my-tool"
            # Choice 3 = Tool; in Tool list, 4 = backend-specialist, 5 = qa-automation; Enter = default dir
            fake_in = io.StringIO("3\n4,5\n\n")
            fake_out = io.StringIO()
            rc = agents.run_init(project, stdin=fake_in, stdout=fake_out)
            self.assertEqual(rc, 0)

            agent_dir = project / ".codex" / "agents"
            installed = sorted(p.name for p in agent_dir.glob("*.toml"))
            self.assertEqual(installed, ["backend-specialist-agent.toml", "qa-automation-agent.toml"])

            manifest = json.loads((project / ".core-agents.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["profile"], "tool")
            self.assertEqual(manifest["roles"], ["backend-specialist", "qa-automation"])

            agents_md = (project / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("luôn ưu tiên cao hơn", agents_md)
            self.assertIn("`backend-specialist-agent`", agents_md)
            self.assertIn("`qa-automation-agent`", agents_md)
            self.assertNotIn("`finance-specialist-agent`", agents_md)

    def test_init_and_update_never_overwrite_existing_project_agents_md_or_custom_agents(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "my-web"
            project.mkdir()
            custom_rules = "# My Custom Project Rules\nAlways use pnpm.\n"
            (project / "AGENTS.md").write_text(custom_rules, encoding="utf-8")
            agent_dir = project / ".codex" / "agents"
            agent_dir.mkdir(parents=True)
            custom_agent = agent_dir / "my-custom-agent.toml"
            custom_agent.write_text('name = "my-custom-agent"\n', encoding="utf-8")

            out = io.StringIO()
            rc = agents.run_init(
                project,
                profile="web",
                roles="orchestrator,frontend-lead",
                assume_yes=True,
                stdout=out,
            )
            self.assertEqual(rc, 0)
            self.assertEqual((project / "AGENTS.md").read_text(encoding="utf-8"), custom_rules)
            self.assertEqual(custom_agent.read_text(encoding="utf-8"), 'name = "my-custom-agent"\n')

            # Simulate outdated managed agent + check status detects it + update refreshes only subscribed roles
            (agent_dir / "frontend-lead-agent.toml").write_text(agents.MANAGED + "stale\n", encoding="utf-8")
            self.assertEqual(agents.run_status(project, stdout=io.StringIO()), 1)
            self.assertEqual(agents.run_update(project, stdout=io.StringIO()), 0)
            self.assertEqual(agents.run_status(project, stdout=io.StringIO()), 0)

            # Removing a role in manifest prunes only that managed TOML, never custom_agent
            manifest = json.loads((project / ".core-agents.json").read_text(encoding="utf-8"))
            manifest["roles"] = ["orchestrator"]
            (project / ".core-agents.json").write_text(json.dumps(manifest), encoding="utf-8")
            self.assertEqual(agents.run_update(project, stdout=io.StringIO()), 0)
            self.assertFalse((agent_dir / "frontend-lead-agent.toml").exists())
            self.assertTrue((agent_dir / "orchestrator-agent.toml").exists())
            self.assertTrue(custom_agent.exists())
            self.assertEqual((project / "AGENTS.md").read_text(encoding="utf-8"), custom_rules)

    def test_update_all_updates_multiple_projects_independently(self):
        with tempfile.TemporaryDirectory() as temporary:
            ws = Path(temporary)
            p_tool = ws / "tool-app"
            p_game = ws / "game-app"
            agents.run_init(p_tool, profile="tool", roles="backend-specialist", assume_yes=True, stdout=io.StringIO())
            agents.run_init(p_game, profile="game", roles="frontend-lead,qa-automation", assume_yes=True, stdout=io.StringIO())

            (p_tool / ".codex/agents/backend-specialist-agent.toml").write_text(agents.MANAGED + "old\n", encoding="utf-8")
            (p_game / ".codex/agents/qa-automation-agent.toml").write_text(agents.MANAGED + "old\n", encoding="utf-8")

            out = io.StringIO()
            self.assertEqual(agents.run_update_all(ws, stdout=out), 0)
            self.assertEqual(agents.run_status(p_tool, stdout=io.StringIO()), 0)
            self.assertEqual(agents.run_status(p_game, stdout=io.StringIO()), 0)
            self.assertEqual(
                sorted(p.name for p in (p_tool / ".codex/agents").glob("*.toml")),
                ["backend-specialist-agent.toml"],
            )
            self.assertEqual(
                sorted(p.name for p in (p_game / ".codex/agents").glob("*.toml")),
                ["frontend-lead-agent.toml", "qa-automation-agent.toml"],
            )
