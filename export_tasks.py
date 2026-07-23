#!/usr/bin/env python3
"""Obsidian Vaultの摂津サウナ関連ノートから状況・ToDoを抽出し、docs/tasks.jsonへ書き出す。

摂津サウナ以外のVault内容（投資・キネコ・ETOLOGUE・日記など）は一切含めない。
実行は手動のみ（自動化しない）。実行後は自分で確認してから
  git add -A && git commit -m "..." && git push
してGitHub Pagesに反映する。
"""
import json
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path

VAULT_DIR = Path.home() / "Documents" / "Obsidian Vault" / "Vault"
STATE_FILE = VAULT_DIR / "STATE.md"
SETTSU_DIR = VAULT_DIR / "05_Projects" / "Settsu-Sauna"

DOCS_DIR = Path(__file__).parent / "docs"
JST = timezone(timedelta(hours=9))

PROJECT_KEYWORD = "摂津サウナ"
NOISE_CLAUSES = {"なし", "特になし", "-", "—", "N/A", "未定"}


def split_clauses(text: str) -> list[str]:
    parts = [p.strip() for p in text.split("。")]
    return [p for p in parts if p and p not in NOISE_CLAUSES and len(p) >= 4]


def parse_state_settsu() -> tuple[str, list[str]]:
    """STATE.mdの「### プロジェクト」表（システム・運用表は除く）から
    摂津サウナ行の (状態, 次の一手の箇条書き) を返す"""
    if not STATE_FILE.exists():
        return "", []
    full_text = STATE_FILE.read_text()
    m = re.search(r"### プロジェクト\n(.*?)(?=\n### |\Z)", full_text, re.S)
    if not m:
        return "", []
    lines = m.group(1).splitlines()
    status_text = ""
    actions: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("|") and "次の一手" in line:
            header_cells = [c.strip() for c in line.strip().strip("|").split("|")]
            col_idx = header_cells.index("次の一手")
            name_idx = header_cells.index("項目") if "項目" in header_cells else 0
            status_idx = header_cells.index("状態") if "状態" in header_cells else None
            i += 1
            if i < len(lines) and re.match(r"^\|?[\s:|-]+\|?$", lines[i].strip()):
                i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if len(cells) > col_idx and PROJECT_KEYWORD in cells[name_idx]:
                    actions.extend(split_clauses(cells[col_idx]))
                    if status_idx is not None and len(cells) > status_idx:
                        status_text = cells[status_idx]
                i += 1
        else:
            i += 1
    return status_text, actions


def parse_next_actions_settsu() -> list[str]:
    """05_Projects/Settsu-Sauna配下のNext Actions/次のアクション節の箇条書きを返す"""
    results: list[str] = []
    if not SETTSU_DIR.exists():
        return results
    for md_file in SETTSU_DIR.rglob("*.md"):
        try:
            text = md_file.read_text(errors="ignore")
        except OSError:
            continue
        for heading in ("## Next Actions", "## 次のアクション"):
            idx = text.find(heading)
            if idx == -1:
                continue
            rest = text[idx + len(heading):]
            m = re.search(r"\n##\s", rest)
            section = rest[: m.start()] if m else rest
            for line in section.splitlines():
                line = line.strip()
                if line.startswith("- "):
                    results.append(line[2:].strip())
    return results


def clean_markdown(text: str) -> str:
    """Obsidian特有の記法をチーム向け表示用に軽く除去する（**太字**、[[Wiki링크|表示名]]）"""
    text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = text.replace("**", "")
    return text.strip()


def dedupe(items: list[str]) -> list[str]:
    seen = set()
    out = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def main() -> None:
    status_text, state_actions = parse_state_settsu()
    next_actions = parse_next_actions_settsu()
    todos = dedupe(state_actions + next_actions)

    payload = {
        "generated": datetime.now(JST).isoformat(timespec="seconds"),
        "status": clean_markdown(status_text),
        "todos": [clean_markdown(t) for t in todos],
    }

    DOCS_DIR.mkdir(exist_ok=True)
    (DOCS_DIR / "tasks.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"exported {len(todos)} todos -> docs/tasks.json")
    for t in todos:
        print(f"  - {t}")


if __name__ == "__main__":
    main()
