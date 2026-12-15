"""Plan stable releases, publish Docker images and maintain the GitHub release log."""
import argparse
import datetime as dt
import hashlib
import html
import json
import os
from pathlib import Path
import re
import subprocess
import time
import urllib.request
import xml.etree.ElementTree as ET

FEED = "https://ganigeorgiev.com/meta/pocketbase/pocketbase/releases.atom?channel=default"
UPSTREAM = "https://ganigeorgiev.com/pocketbase/pocketbase/releases"
IMAGE = "fkteams/pocketbase"
SOURCE = "https://github.com/wsshow/pocketbase"
VERSION = r"[0-9]+\.[0-9]+\.[0-9]+"
ARCHES = ("amd64", "arm64")
CHANGELOG = Path("CHANGELOG.md")
README = Path("README.md")
STATUS = Path(".github/status.json")
MARKER = "<!-- releases -->"


def run(*args):
    subprocess.run(args, check=True)


def output(*args):
    return subprocess.check_output(args, text=True).strip()


def key(version):
    return tuple(map(int, version.split(".")))


def parse_feed(data):
    releases = {}
    for entry in ET.fromstring(data).findall("{*}entry"):
        title = entry.findtext("{*}title", "").strip()
        match = re.fullmatch(rf"v({VERSION})(?: release)?", title)
        if not match:
            continue
        # Only carry plain text into our log. Never run feed content as shell code.
        content = entry.findtext("{*}content", "")
        block = re.search(r"<pre\b[^>]*>(.*?)</pre>", content, re.S)
        lines = html.unescape(block[1]).splitlines() if block else []
        bullets = [line[2:].strip()[:300] for line in lines if line.startswith("- ")]
        releases[match[1]] = bullets[:5]
    if not releases:
        raise ValueError("No stable versions in the upstream feed")
    return releases


def fetch_feed():
    for attempt in range(3):
        try:
            with urllib.request.urlopen(FEED, timeout=30) as response:
                return parse_feed(response.read())
        except (OSError, ET.ParseError, ValueError):
            if attempt == 2:
                raise
            time.sleep(5)


def plan(releases, previous):
    versions = sorted(releases, key=key)
    if not previous:
        return versions[-1:]
    if key(versions[-1]) < key(previous):
        raise ValueError(f"Upstream feed is older than the last release {previous}")
    return [v for v in versions if key(v) > key(previous)]


def latest_entry(log):
    match = re.search(rf"^## v({VERSION}) — .*?\n(.*?)(?=^## v|\Z)", log, re.M | re.S)
    return (match[1], match[2].strip()) if match else (None, None)


def check(path):
    releases = fetch_feed()
    previous, _ = latest_entry(CHANGELOG.read_text())
    pending = plan(releases, previous)
    latest = max(releases, key=key)
    print(f"Latest stable: {latest}. Pending: {pending}")
    path.write_text(json.dumps({"latest": latest, "pending": {v: releases[v] for v in pending}}))
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as stream:
            print(f"pending={'true' if pending else 'false'}", file=stream)


def smoke(image, version, arch):
    platform = f"--platform=linux/{arch}"
    actual = output("docker", "run", "--rm", platform, image, "--version")
    if actual != f"pocketbase version {version}":
        raise ValueError(f"Unexpected executable: {actual}")
    container = output("docker", "run", "-d", platform, image)
    try:
        for _ in range(45):
            result = subprocess.run(["docker", "exec", container, "wget", "-qO-",
                                     "http://127.0.0.1:8090/api/health"], capture_output=True)
            if result.returncode == 0 and json.loads(result.stdout).get("code") == 200:
                print(f"{image} {arch}: healthy", flush=True)
                return
            time.sleep(1)
        raise RuntimeError(f"Health check failed for {image} on {arch}")
    finally:
        run("docker", "rm", "-f", container)


def build(version, push=False):
    if not re.fullmatch(VERSION, version):
        raise ValueError("Invalid version")
    base = ["docker", "buildx", "build", "--build-arg", f"PB_VERSION={version}"]
    for arch in ARCHES:
        local = f"local/pocketbase-test:{version}-{arch}"
        run(*base, "--platform", f"linux/{arch}", "--load", "-t", local, ".")
        smoke(local, version, arch)
    if push:
        run(*base, "--platform", "linux/amd64,linux/arm64",
            "--annotation", f"index:org.opencontainers.image.source={SOURCE}",
            "--annotation", f"index:org.opencontainers.image.version={version}",
            "-t", f"{IMAGE}:{version}", "--push", ".")


def remote_index(tag):
    result = subprocess.run(["docker", "buildx", "imagetools", "inspect", "--raw",
                             f"{IMAGE}:{tag}"], capture_output=True)
    if result.returncode:
        error = result.stderr.decode().strip()
        if error.endswith(f"{IMAGE}:{tag}: not found") or "manifest unknown" in error.lower():
            return None
        raise RuntimeError(error)
    manifest = json.loads(result.stdout)
    annotations = manifest.get("annotations", {})
    version = annotations.get("org.opencontainers.image.version", "")
    platforms = [m.get("platform", {}) for m in manifest.get("manifests", [])]
    if (annotations.get("org.opencontainers.image.source") != SOURCE
            or not re.fullmatch(VERSION, version)
            or not set(ARCHES).issubset(p.get("architecture") for p in platforms if p.get("os") == "linux")):
        raise ValueError(f"Unexpected image at {IMAGE}:{tag}, refusing to overwrite")
    return version, "sha256:" + hashlib.sha256(result.stdout).hexdigest()


def publish_image(version):
    # A retry after pushing the immutable version only needs to finish moving aliases.
    index = remote_index(version)
    if index is None:
        build(version, push=True)
        index = remote_index(version)
    if not index or index[0] != version:
        raise ValueError(f"Invalid or missing remote image for {version}")
    digest = index[1]
    for alias in (version.rsplit(".", 1)[0], "latest"):
        current = remote_index(alias)
        if current == index:
            continue
        if current and key(current[0]) > key(version):
            raise ValueError(f"Refusing to downgrade {alias} from {current[0]}")
        run("docker", "buildx", "imagetools", "create", "-t", f"{IMAGE}:{alias}",
            f"{IMAGE}@{digest}")
        if remote_index(alias) != index:
            raise ValueError(f"Failed to verify {alias}")
    return digest


def commit(message, *paths):
    run("git", "add", "--", *paths)
    run("git", "commit", "-m", message, "--", *paths)
    run("git", "push", "origin", "HEAD:main")


def record(version, bullets, digest):
    log = CHANGELOG.read_text()
    if log.count(MARKER) != 1:
        raise ValueError("Missing changelog marker")
    url = f"{UPSTREAM}?filter=tag%3D%27v{version}%27"
    body = (f"[PocketBase v{version} 官方发布说明]({url})\n\n"
            f"- 镜像 `{IMAGE}:{version}`\n"
            f"- 平台 `linux/amd64`、`linux/arm64`\n"
            f"- 镜像索引 `{digest}`\n\n"
            f"```sh\ndocker pull {IMAGE}:{version}\n```")
    if bullets:
        body += "\n\n上游更新摘录（最多 5 条）\n\n" + "\n".join(f"    - {b}" for b in bullets)
    date = dt.datetime.now(dt.timezone.utc).date()
    entry = f"## v{version} — {date}\n\n{body}"
    updated, count = re.subn(r"<!-- version -->.*?<!-- /version -->",
                             f"<!-- version -->`{version}`<!-- /version -->", README.read_text())
    if count != 1:
        raise ValueError("Missing README version marker")
    README.write_text(updated)
    CHANGELOG.write_text(log.replace(MARKER, MARKER + "\n\n" + entry))
    commit(f"release: PocketBase v{version}", README, CHANGELOG)


def sync_release():
    # Only the newest entry can be incomplete: each release finishes before the next starts.
    version, notes = latest_entry(CHANGELOG.read_text())
    if not version:
        return
    tag = f"v{version}"
    published = output("gh", "release", "list", "--exclude-drafts", "--limit", "10",
                       "--json", "tagName", "--jq", ".[].tagName").splitlines()
    if tag not in published:
        target = output("git", "log", "-1", "--format=%H", "-S", f"## {tag} —", "--", CHANGELOG)
        subprocess.run(["gh", "release", "create", tag, "--target", target,
                        "--title", f"PocketBase {tag}", "--notes-file", "-"],
                       input=notes, text=True, check=True)


def keepalive(latest):
    now = dt.datetime.now(dt.timezone.utc)
    last = int(output("git", "log", "-1", "--format=%ct"))
    if now.timestamp() - last >= 45 * 86400:
        state = {"upstream_version": latest, "last_checked": now.date().isoformat()}
        STATUS.write_text(json.dumps(state, indent=2) + "\n")
        commit("chore: record latest stable PocketBase version check", STATUS)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("action", choices=["check", "test", "publish", "sync", "keepalive"])
    cli.add_argument("--plan", type=Path, default=Path(os.getenv("RUNNER_TEMP", "/tmp")) / "pb-plan.json")
    cli.add_argument("--version")
    args = cli.parse_args()
    if args.action == "check":
        check(args.plan)
    elif args.action == "sync":
        sync_release()
    elif args.action == "test":
        build(args.version or json.loads(args.plan.read_text())["latest"])
    else:
        data = json.loads(args.plan.read_text())
        if args.action == "keepalive":
            keepalive(data["latest"])
        else:
            for version, bullets in data["pending"].items():
                digest = publish_image(version)
                record(version, bullets, digest)
                sync_release()


if __name__ == "__main__":
    main()
