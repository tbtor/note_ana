#!/usr/bin/env python3
"""
CSVのtitleをファイル名、contentを中身としてMarkdownファイルを出力する
"""
import csv
import os
import re
from pathlib import Path

CSV_PATH = Path(__file__).parent / "note_agent.csv"
OUTPUT_DIR = Path(__file__).parent / "markdown_notes"
MAX_FILENAME_LEN = 200  # ファイル名の最大文字数


def sanitize_filename(title: str, id_: str) -> str:
    """ファイル名に使えない文字を除去し、長さを制限する"""
    # ファイル名に使えない文字をアンダースコアに
    invalid = r'[<>:"/\\|?*\n\r\t]'
    safe = re.sub(invalid, "_", title)
    # 前後の空白・連続アンダースコアを整理
    safe = re.sub(r"_+", "_", safe).strip("_ ")
    if not safe:
        safe = f"untitled_{id_}"
    # 長さ制限（拡張子分を考慮）
    if len(safe) > MAX_FILENAME_LEN - 3:  # .md
        safe = safe[: MAX_FILENAME_LEN - 3]
    return safe.rstrip("_ ") or f"untitled_{id_}"


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    seen = {}  # 重複タイトル用に id で一意化

    with open(CSV_PATH, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if "title" not in reader.fieldnames or "content" not in reader.fieldnames:
            print("CSVに title または content 列がありません")
            return

        count = 0
        for row in reader:
            id_ = row.get("id", str(count))
            title = (row.get("title") or "").strip()
            content = row.get("content") or ""

            base = sanitize_filename(title, id_)
            if base in seen:
                base = f"{base}_{id_}"
            seen[base] = True

            path = OUTPUT_DIR / f"{base}.md"
            path.write_text(content, encoding="utf-8")
            count += 1

    print(f"完了: {count} 件のMarkdownを {OUTPUT_DIR} に出力しました。")


if __name__ == "__main__":
    main()
