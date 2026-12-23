import os
from pathlib import Path
import subprocess
import tempfile
import textwrap
import unittest


WORKFLOW = Path(".github/workflows/parallel-slate.yml")


class DispatchWorkflowTests(unittest.TestCase):
    def test_dispatch_requires_successful_models_and_publication(self):
        workflow = WORKFLOW.read_text()
        step = workflow.split("      - name: Notify cross-sport parlay builder\n", 1)[1]
        self.assertIn("success() && needs.v15-primary.result == 'success'", step)
        self.assertIn("needs.v16-shadow.result == 'success'", step)
        self.assertLess(workflow.index("git push origin main"), workflow.index("      - name: Notify cross-sport"))

    def run_dispatch(self, token, has_pat, gh_status):
        step = WORKFLOW.read_text().split("      - name: Notify cross-sport parlay builder\n", 1)[1]
        script = textwrap.dedent(step.split("        run: |\n", 1)[1])
        with tempfile.TemporaryDirectory() as directory:
            gh = Path(directory) / "gh"
            gh.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$CALL_FILE"\nexit "$GH_STATUS"\n')
            gh.chmod(0o755)
            call_file = Path(directory) / "call"
            env = dict(os.environ, PATH=directory + os.pathsep + os.environ["PATH"],
                       GH_TOKEN=token, HAS_CROSS_REPO_TOKEN=has_pat,
                       GH_STATUS=str(gh_status), CALL_FILE=str(call_file))
            result = subprocess.run(["bash", "-e", "-c", script], env=env, text=True, capture_output=True)
            args = call_file.read_text().splitlines() if call_file.exists() else []
            return result, args

    def test_successful_dispatch(self):
        result, args = self.run_dispatch("token", "true", 0)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(args, ["api", "--method", "POST",
                                "repos/eookodik/Cross-Sport-Parlay-Builder/dispatches",
                                "-f", "event_type=model-updated"])

    def test_missing_or_insufficient_token_warns(self):
        for token, status in (("", 0), ("workflow-token", 1)):
            with self.subTest(token=token):
                result, args = self.run_dispatch(token, "false", status)
                self.assertEqual(result.returncode, 0)
                self.assertIn("::warning::", result.stdout)
                self.assertEqual(bool(args), bool(token))

    def test_configured_pat_failure_is_reported(self):
        result, _ = self.run_dispatch("token", "true", 1)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("::error::", result.stdout)


if __name__ == "__main__":
    unittest.main()
