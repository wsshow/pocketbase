import datetime as dt
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import release as r


class Releases(unittest.TestCase):
    def test_feed(self):
        feed = """<feed xmlns="http://www.w3.org/2005/Atom">
        <entry><title>v1.0.0-rc.1 release</title></entry>
        <entry><title>v0.43.1 release</title><content type="html">&lt;pre&gt;- Update
        &lt;/pre&gt;</content></entry></feed>"""
        self.assertEqual(r.parse_feed(feed), {"0.43.1": ["Update"]})
        with self.assertRaises(ValueError):
            r.parse_feed("<feed/>")

    def test_bootstrap_and_catchup(self):
        versions = ["0.9.9", "0.10.1", "0.10.0"]
        self.assertEqual(r.plan(versions, None), ["0.10.1"])
        self.assertEqual(r.plan(versions, "0.9.9"), ["0.10.0", "0.10.1"])
        self.assertEqual(r.plan(versions, "0.10.1"), [])
        with self.assertRaises(ValueError):
            r.plan(versions, "0.11.0")

    @patch.object(r, "build")
    @patch.object(r, "run")
    @patch.object(r, "remote_index")
    def test_resume_after_partial_push(self, inspect, run, build):
        index = ("0.43.1", "sha256:test")
        inspect.side_effect = [index, index, None, index]
        self.assertEqual(r.publish_image("0.43.1"), index[1])
        build.assert_not_called()
        run.assert_called_once_with("docker", "buildx", "imagetools", "create", "-t",
                                    r.IMAGE + ":latest", r.IMAGE + "@" + index[1])

    @patch.object(r, "remote_index")
    def test_no_alias_downgrade(self, inspect):
        inspect.side_effect = [("0.43.1", "digest1"), ("0.43.2", "digest2")]
        with self.assertRaisesRegex(ValueError, "downgrade"):
            r.publish_image("0.43.1")

    @patch.object(subprocess, "run")
    def test_registry_failure_is_not_a_missing_tag(self, run):
        run.return_value = subprocess.CompletedProcess([], 1, stderr=b"access denied")
        with self.assertRaises(RuntimeError):
            r.remote_index("latest")
        run.return_value = subprocess.CompletedProcess([], 1, stderr=b"docker.io/fkteams/pocketbase:latest: not found")
        self.assertIsNone(r.remote_index("latest"))

    @patch.object(r, "commit")
    def test_notes_and_retry(self, commit):
        with tempfile.TemporaryDirectory() as tmp, patch.object(r, "CHANGELOG", Path(tmp)/"log"), \
                patch.object(r, "README", Path(tmp)/"readme"):
            r.CHANGELOG.write_text(r.MARKER)
            r.README.write_text("<!-- version -->pending<!-- /version -->")
            r.record("0.43.0", [], "old")
            r.record("0.43.1", ["Fixed a bug"], "sha256:test")
            version, notes = r.latest_entry(r.CHANGELOG.read_text())
            self.assertEqual(version, "0.43.1")
            self.assertIn("Fixed a bug", notes)
            self.assertNotIn("0.43.0", notes)
            self.assertIn(version, r.README.read_text())
            with patch.object(r, "output", side_effect=["v0.43.0", "hash", "v0.43.1"]), \
                    patch.object(subprocess, "run") as run:
                r.sync_release()
                r.sync_release()
                run.assert_called_once()
                self.assertIn("v0.43.1", run.call_args.args[0])
                self.assertEqual(run.call_args.kwargs["input"], notes)

    @patch.object(r, "commit")
    @patch.object(r, "output")
    def test_keepalive_threshold(self, output, commit):
        now = int(dt.datetime.now(dt.timezone.utc).timestamp())
        with tempfile.TemporaryDirectory() as tmp, patch.object(r, "STATUS", Path(tmp)/"status.json"):
            output.return_value = str(now - 44 * 86400)
            r.keepalive("0.43.1")
            commit.assert_not_called()
            output.return_value = str(now - 45 * 86400)
            r.keepalive("0.43.1")
            commit.assert_called_once()
            self.assertEqual(json.loads(r.STATUS.read_text())["upstream_version"], "0.43.1")
