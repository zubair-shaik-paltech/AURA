class ToolRegistry:
    _registry = {}

    @classmethod
    def register(cls, tool_name: str, handler):
        cls._registry[tool_name] = handler

    @classmethod
    def get(cls, tool_name: str, default = None):
        return cls._registry.get(tool_name, default)

    @classmethod
    def all(cls):
        return cls._registry
    
    @classmethod
    def clear(cls):
        cls._registry = {}

    @classmethod
    def getTools(cls):
        return cls._registry.keys()