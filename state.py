from dataclasses import dataclass, field


@dataclass
class AgentState:
    files: list[str] = field(default_factory=list)
    processed_files: list[str] = field(default_factory=list)
    current_file: str | None = None
    current_text: str | None = None
    finished: bool = False

    def to_dict(self) -> dict:
        return {
            "files": self.files,
            "processed_files": self.processed_files,
            "current_file": self.current_file,
            "current_text": self.current_text,
            "finished": self.finished,
        }
