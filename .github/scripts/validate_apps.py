#!/usr/bin/env python3
"""Store-specific checks for the ert11er Umbrel Community App Store.

Run from anywhere:

    python3 .github/scripts/validate_apps.py

Exits 1 when an app violates a required rule. Warnings do not fail the run.
The official Umbrel linter remains the authority for Umbrel acceptance; this
script enforces the conventions documented in agents.md and catches the
packaging mistakes that break installs.
"""

from __future__ import annotations

import os
import re
import sys

try:
    import yaml
except ImportError:  # pragma: no cover - friendly message instead of traceback
    sys.exit("PyYAML is required: pip install pyyaml")

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STORE_FILE = os.path.join(ROOT, "umbrel-app-store.yml")
RENOVATE_FILE = os.path.join(ROOT, "renovate.json")

REQUIRED_MANIFEST_KEYS = [
    "manifestVersion",
    "id",
    "name",
    "tagline",
    "icon",
    "category",
    "version",
    "port",
    "developer",
    "website",
    "submitter",
    "submission",
    "repo",
    "support",
    "gallery",
]
ALLOWED_CATEGORIES = {
    "ai",
    "bitcoin",
    "files",
    "finance",
    "gaming",
    "media",
    "networking",
    "productivity",
    "social",
    "utilities",
}
PINNED_IMAGE = re.compile(r"^[^\s]+:([^@\s]+)@sha256:[0-9a-f]{64}$")
APP_DATA = "${APP_DATA_DIR}"


class Report:
    def __init__(self) -> None:
        self.errors: list[tuple[str, str]] = []
        self.warnings: list[tuple[str, str]] = []

    def error(self, app: str, msg: str) -> None:
        self.errors.append((app, msg))

    def warn(self, app: str, msg: str) -> None:
        self.warnings.append((app, msg))

    def ok(self) -> bool:
        return not self.errors

    def dump(self) -> None:
        apps = sorted({a for a, _ in self.errors} | {a for a, _ in self.warnings})
        for app in apps:
            print(app)
            for a, msg in self.errors:
                if a == app:
                    print(f"  ERROR   {msg}")
            for a, msg in self.warnings:
                if a == app:
                    print(f"  warning {msg}")
            print()
        print(f"{len(self.errors)} error(s), {len(self.warnings)} warning(s)")


def load_yaml(path: str):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def discover(store_id: str) -> list[str]:
    prefix = f"{store_id}-"
    return sorted(
        d
        for d in os.listdir(ROOT)
        if d.startswith(prefix)
        and os.path.isdir(os.path.join(ROOT, d))
        and os.path.isfile(os.path.join(ROOT, d, "umbrel-app.yml"))
    )


def committed_under(path: str) -> bool:
    for _, _, files in os.walk(path):
        if files:
            return True
    return False


def check_manifest(app: str, report: Report, port_seen: dict[int, str]) -> dict:
    path = os.path.join(ROOT, app, "umbrel-app.yml")
    try:
        m = load_yaml(path)
    except Exception as exc:  # noqa: BLE001 - report the parser message
        report.error(app, f"umbrel-app.yml does not parse: {exc}")
        return {}
    if not isinstance(m, dict):
        report.error(app, "umbrel-app.yml is not a mapping")
        return {}

    for key in REQUIRED_MANIFEST_KEYS:
        if key not in m or m[key] in (None, "", []):
            if key == "gallery" and key in m:
                continue
            report.error(app, f"umbrel-app.yml is missing `{key}`")

    if m.get("manifestVersion") != 1:
        report.error(app, "manifestVersion must be 1")
    if m.get("id") != app:
        report.error(app, f"id `{m.get('id')}` does not match folder `{app}`")

    category = m.get("category")
    if not isinstance(category, str) or category != category.lower():
        report.error(app, "category must be a lowercase string")
    elif category not in ALLOWED_CATEGORIES:
        report.error(
            app,
            f"category `{category}` is not one of {', '.join(sorted(ALLOWED_CATEGORIES))}",
        )

    port = m.get("port")
    if not isinstance(port, int) or not (1 <= port <= 65535):
        report.error(app, f"port `{port}` is not a valid TCP port")
    else:
        if port in (80, 443):
            report.error(app, f"port {port} is reserved by umbrelOS")
        if port in port_seen:
            report.error(app, f"port {port} is also used by {port_seen[port]}")
        else:
            port_seen[port] = app

    storage = m.get("storage")
    if not isinstance(storage, dict) or storage.get("dataRoot") != "data":
        report.error(app, "manifest must declare `storage: {dataRoot: data}`")

    # Optional Renovate wiring: an annotation must have a matching packageRule.
    text = open(path, encoding="utf-8").read()
    annotations = re.findall(
        r"#\s*renovate:\s*datasource=\S+\s+depName=(\S+)\s*\n\s*version:", text
    )
    if annotations:
        try:
            rules = load_yaml(RENOVATE_FILE).get("packageRules", [])
        except Exception:  # noqa: BLE001
            rules = []
        covered = {
            name
            for rule in rules
            for name in rule.get("matchPackageNames", [])
            if isinstance(name, str)
        }
        for dep in annotations:
            if dep not in covered:
                report.warn(
                    app,
                    f"renovate annotation for `{dep}` has no matching packageRules entry",
                )
    return m


def check_compose(app: str, report: Report, manifest: dict) -> None:
    path = os.path.join(ROOT, app, "docker-compose.yml")
    try:
        c = load_yaml(path)
    except Exception as exc:  # noqa: BLE001
        report.error(app, f"docker-compose.yml does not parse: {exc}")
        return
    if not isinstance(c, dict) or not isinstance(c.get("services"), dict):
        report.error(app, "docker-compose.yml has no services")
        return

    services = c["services"]
    if not isinstance(services.get("app_proxy"), dict):
        # NetBird publishes its own front directly because it needs h2c gRPC.
        port = manifest.get("port")
        publishes = False
        for svc in services.values():
            for spec in (svc or {}).get("ports", []) or []:
                if isinstance(spec, str) and re.match(rf"^(\S+:)?{port}:", spec):
                    publishes = True
        if not publishes:
            report.error(
                app,
                "no `app_proxy` service and no service publishes the manifest port",
            )
    else:
        proxy = services["app_proxy"]
        env = proxy.get("environment") or {}
        if isinstance(env, list):
            env = dict(item.split("=", 1) for item in env if "=" in item)
        host = str(env.get("APP_HOST", ""))
        match = re.match(rf"^{re.escape(app)}_(.+)_1$", host)
        if not match:
            report.error(
                app,
                f"app_proxy APP_HOST `{host}` must be `{app}_<service>_1`",
            )
        elif match.group(1) not in services:
            report.error(
                app,
                f"app_proxy APP_HOST points at undefined service `{match.group(1)}`",
            )
        if not re.match(r"^\d+$", str(env.get("APP_PORT", ""))):
            report.error(app, "app_proxy APP_PORT must be a number")
        if proxy.get("ports"):
            report.error(app, "app_proxy must not publish a host port")

    if c.get("volumes"):
        report.error(app, "top-level named volumes are not allowed; use ${APP_DATA_DIR}")
    networks = c.get("networks")
    if isinstance(networks, dict) and networks:
        report.warn(app, "top-level `networks:` is unnecessary for Umbrel apps")

    for name, svc in services.items():
        if not isinstance(svc, dict):
            report.error(app, f"service `{name}` is not a mapping")
            continue

        if "build" in svc:
            report.error(app, f"service `{name}` uses `build:`; ship a prebuilt image")
        if "container_name" in svc:
            report.error(app, f"service `{name}` sets `container_name`")

        if name != "app_proxy":
            image = str(svc.get("image", ""))
            if not image:
                report.error(app, f"service `{name}` has no image")
            else:
                match = PINNED_IMAGE.match(image)
                if not match:
                    report.error(
                        app,
                        f"service `{name}` image `{image}` must be tag@sha256:<64 hex>",
                    )
                elif match.group(1) == "latest":
                    report.error(
                        app,
                        f"service `{name}` uses `latest`; pin a version tag + digest",
                    )
            restart = svc.get("restart")
            if restart != "on-failure":
                report.warn(
                    app,
                    f"service `{name}` restart is `{restart}`; use `on-failure`",
                )

        if svc.get("ports") and name != "app_proxy":
            report.warn(
                app,
                f"service `{name}` publishes host ports; justify it (NetBird gRPC/STUN does)",
            )

        for source in svc.get("volumes") or []:
            check_volume(app, report, source)


def check_volume(app: str, report: Report, spec) -> None:
    if isinstance(spec, dict):
        source = str(spec.get("source", ""))
    else:
        source = str(spec).split(":", 1)[0]
    if not source:
        return

    if source.startswith(f"{APP_DATA}/"):
        rel = source[len(APP_DATA) + 1 :]
        target = os.path.join(ROOT, app, rel)
        if rel == "data" or rel.startswith("data/"):
            if not os.path.isdir(target):
                report.error(app, f"bind source `{source}` is not committed at `{rel}/`")
            elif not committed_under(target):
                report.error(
                    app,
                    f"bind source `{source}` has no committed file (add `{rel}/.gitkeep`)",
                )
        else:
            if not (
                os.path.isfile(target)
                or os.path.isfile(target + ".template")
                or os.path.isdir(target)
            ):
                report.warn(
                    app,
                    f"bind source `{source}` is neither shipped nor a `*.template`",
                )
    elif source.startswith("${"):
        return
    elif source.startswith("/dev/"):
        return
    elif source.startswith("/"):
        report.warn(app, f"host mount `{source}` should be justified in the PR")


def main() -> int:
    try:
        store = load_yaml(STORE_FILE)
    except Exception as exc:  # noqa: BLE001
        sys.exit(f"cannot read umbrel-app-store.yml: {exc}")
    store_id = str(store.get("id", "")).strip()
    if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", store_id):
        sys.exit(f"umbrel-app-store.yml has invalid id `{store_id}`")

    apps = discover(store_id)
    if not apps:
        sys.exit(f"no `{store_id}-*` app folders with umbrel-app.yml found")

    report = Report()
    port_seen: dict[int, str] = {}
    for app in apps:
        manifest = check_manifest(app, report, port_seen)
        check_compose(app, report, manifest)

    report.dump()
    return 0 if report.ok() else 1


if __name__ == "__main__":
    raise SystemExit(main())
