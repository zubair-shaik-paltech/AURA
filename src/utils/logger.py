import os
from contextlib import contextmanager
from src.utils.execution_context import ExecutionContext

class FrameworkLogger:
    def __init__(self):
        self.context = None
        self.log_file = None
        self.indent_level = 0
        self.indent_unit = "   "

    # ---------- RUNTIME ATTACHMENT ----------

    def attach_execution(self, base_dir: str, context: ExecutionContext):
        self.context = context
        self.log_file = os.path.join(base_dir, "logs", "execution.log")
        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)

    # ---------- INTERNAL ----------

    def _indent(self):
        return self.indent_unit * self.indent_level

    def _write(self, level: str, message: str):
        event_id = self.context.next_event_id() if self.context else None
        prefix = self._indent()

        console_line = f"{prefix}{message}"
        print(console_line)

        if self.log_file:
            path = f"[{self.context.current_path()}]" if self.context else ""
            eid = f"[eid:{event_id:06d}]"
            file_line = f"{eid} [{level}] {path} {message}"

            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(file_line + "\n")

    # ---------- PUBLIC API ----------

    def info(self, msg): self._write("INFO", msg)
    def success(self, msg): self._write("PASS", msg)
    def failure(self, msg): self._write("FAIL", msg)

    @contextmanager
    def block(self, title: str):
        self.info(title)
        self.indent_level += 1
        try:
            if self.context:
                self.context.push(title)
            yield
        finally:
            if self.context:
                self.context.pop()
            self.indent_level -= 1


# 🔒 SINGLETON (UNCHANGED IMPORTS)
framework_logger = FrameworkLogger()