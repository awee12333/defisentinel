from .db import get_db
from .models import TokenUsage

class TokenTracker:
    def __init__(self, run_id: str, db_path: str | None = None):
        self.run_id = run_id
        self.conn = get_db(db_path)
        self._usage: list[TokenUsage] = []

    def record(self, agent_name: str, prompt_tokens: int, completion_tokens: int, model: str = ""):
        total = prompt_tokens + completion_tokens
        self.conn.execute(
            "INSERT INTO token_usage (run_id, agent_name, prompt_tokens, completion_tokens, total_tokens, model) VALUES (?,?,?,?,?,?)",
            (self.run_id, agent_name, prompt_tokens, completion_tokens, total, model)
        )
        self.conn.commit()
        usage = TokenUsage(agent_name=agent_name, prompt_tokens=prompt_tokens, completion_tokens=completion_tokens, total_tokens=total, model=model)
        self._usage.append(usage)
        return usage

    def get_total(self) -> int:
        row = self.conn.execute("SELECT COALESCE(SUM(total_tokens),0) as t FROM token_usage WHERE run_id=?", (self.run_id,)).fetchone()
        return row["t"]

    def get_all(self) -> list[TokenUsage]:
        return list(self._usage)
