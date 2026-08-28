from pathlib import Path
import json
from datetime import datetime

BASE = Path(__file__).resolve().parents[1]

categories = {
    "01_scripts": "Скрипты",
    "02_control": "Контроль",
    "03_diploma": "Диплом",
}

files = []

for path in sorted(BASE.rglob("*")):
    if not path.is_file():
        continue

    if "03_index" in path.parts:
        continue

    suffix = path.suffix.lower()

    if suffix not in {".pdf", ".docx", ".txt", ".md"}:
        continue

    category = None
    for key, title in categories.items():
        if key in path.as_posix():
            category = title
            break

    files.append({
        "file": str(path.relative_to(BASE)),
        "name": path.name,
        "type": suffix.lstrip("."),
        "category": category or "source",
        "size_bytes": path.stat().st_size,
    })

manifest = {
    "corpus": "plekt_pryamoe_vnushenie",
    "generated_at": datetime.now().isoformat(),
    "total_files": len(files),
    "files": files,
}

(BASE / "03_index/manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)

lines = [
    "# PLEKT — Прямое внушение",
    "",
    f"Дата индексации: {manifest['generated_at']}",
    "",
    f"Всего файлов: **{len(files)}**",
    "",
    "## Файлы",
    "",
]

for item in files:
    lines.append(
        f"- `{item['file']}` — {item['category']} — {item['type']} — {item['size_bytes']} bytes"
    )

(BASE / "03_index/corpus_index.md").write_text(
    "\n".join(lines) + "\n",
    encoding="utf-8",
)

print(f"INDEXED: {len(files)}")
print(f"MANIFEST: {BASE / '03_index/manifest.json'}")
print(f"INDEX: {BASE / '03_index/corpus_index.md'}")
