from typing import Literal

from pydantic import BaseModel


class AgentAction(BaseModel):
    action: Literal["LIST_FILES", "READ_FILE", "WRITE_FILE", "FINISH"]
    path: str | None = None
    content: str | None = None
