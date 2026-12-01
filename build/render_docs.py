"""Regenerate the parts of the docs that come from code, so they never drift.

    README.md            the Tools, Prompts and Resources reference (from the live MCP server)
    docs/OUTPUT_SPEC.md  the skeleton for every intent (from src/trinity/fourier.py)

Run:  python build/render_docs.py
"""
from __future__ import annotations

import re
from pathlib import Path

import anyio
from mcp import Client

from trinity import fourier as FO
from trinity.server import mcp

ROOT = Path(__file__).resolve().parents[1]


def _type(spec: dict) -> str:
    if "enum" in spec:
        return "string: " + " | ".join(spec["enum"])
    if "anyOf" in spec:
        parts = [_type(s) for s in spec["anyOf"] if s.get("type") != "null"]
        return " or ".join(parts)
    return spec.get("type", "any")


def _swap(text: str, name: str, body: str) -> str:
    start, end = f"<!-- trinity:{name}:start -->", f"<!-- trinity:{name}:end -->"
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if not pattern.search(text):
        raise SystemExit(f"marker {name} missing")
    return pattern.sub(lambda _: f"{start}\n{body.rstrip()}\n{end}", text)


async def reference() -> dict[str, str]:
    out = {}
    async with Client(mcp) as c:
        rows = []
        for t in (await c.list_tools()).tools:
            props = t.input_schema.get("properties", {})
            req = set(t.input_schema.get("required", []))
            desc = " ".join((t.description or "").split())
            rows.append(f"- **{t.name}**")
            rows.append(f"  - Title: {t.title}")
            rows.append(f"  - Description: {desc}")
            if props:
                rows.append("  - Parameters:")
                for name, spec in props.items():
                    opt = "" if name in req else f", optional, default `{spec.get('default')}`"
                    rows.append(f"    - `{name}` ({_type(spec)}{opt}): {spec.get('description', '')}")
            else:
                rows.append("  - Parameters: none")
            ro = bool(t.annotations and t.annotations.read_only_hint)
            rows.append(f"  - Read-only: **{str(ro).lower()}**")
            rows.append("")
        out["tools"] = "\n".join(rows)
        prows = ["| Prompt | Arguments | What it does |", "|---|---|---|"]
        for p in (await c.list_prompts()).prompts:
            args = ", ".join(f"`{a.name}`" + ("" if a.required else " (optional)") for a in p.arguments or []) or "none"
            prows.append(f"| `{p.name}` | {args} | {' '.join((p.description or '').split())} |")
        out["prompts"] = "\n".join(prows)
        rrows = ["| Resource | What it holds |", "|---|---|"]
        for r in (await c.list_resources()).resources:
            rrows.append(f"| `{r.uri}` | {r.description} |")
        for r in (await c.list_resource_templates()).resource_templates:
            rrows.append(f"| `{r.uri_template}` | {r.description} |")
        out["resources"] = "\n".join(rrows)
    return out


def main() -> None:
    ref = anyio.run(reference)
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    for k, v in ref.items():
        text = _swap(text, k, v)
    readme.write_text(text, encoding="utf-8")

    spec = ROOT / "docs" / "OUTPUT_SPEC.md"
    text = spec.read_text(encoding="utf-8")
    blocks = []
    for intent in ("notes", "revise", "drill", "doubt", "plan", "overview"):
        blocks.append(f"### `{intent}`\n\n```markdown\n{FO.skeleton(intent)}\n```\n")
    text = _swap(text, "skeletons", "\n".join(blocks))
    text = _swap(text, "lenses", "```text\n" + FO.LENSES + "\n\n" + FO.VOICE + "\n\n" + FO.WEB_RULES + "\n```")
    spec.write_text(text, encoding="utf-8")
    print("README.md and docs/OUTPUT_SPEC.md regenerated")


if __name__ == "__main__":
    main()
