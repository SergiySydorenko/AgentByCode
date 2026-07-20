from pathlib import Path

INPUT_DIR = Path("input")
OUTPUT_DIR = Path("output")


def list_files() -> list[str]:
    return sorted(p.name for p in INPUT_DIR.glob("*.txt"))


def read_file(path: str) -> str:
    return (INPUT_DIR / path).read_text(encoding="utf-8")


def write_file(path: str, content: str) -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    (OUTPUT_DIR / path).write_text(content, encoding="utf-8")
