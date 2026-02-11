class ExecutionContext:
    def __init__(self):
        self.stack = []
        self.node_counter = 0
        self.event_counter = 0   # 🔥 GLOBAL

    def push(self, name: str):
        self.node_counter += 1
        node = {
            "id": f"node_{self.node_counter:04d}",
            "name": name
        }
        self.stack.append(node)
        return node["id"]

    def pop(self):
        if self.stack:
            self.stack.pop()

    def current_node(self):
        return self.stack[-1] if self.stack else None

    def next_event_id(self) -> int:
        self.event_counter += 1
        return self.event_counter

    def current_path(self) -> str:
        return " > ".join(node["name"] for node in self.stack)