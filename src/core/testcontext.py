from threading import Lock


class TestContext:
    """
    Global test context shared across the entire framework.
    Thread-safe singleton.
    """

    _instance = None
    _lock = Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(TestContext, cls).__new__(cls)
                cls._instance._data = {}
        return cls._instance

    # ---------------- BASIC OPS ---------------- #

    def set(self, key: str, value):
        self._data[key] = value

    def get(self, key: str, default=None):
        return self._data.get(key, default)

    def has(self, key: str) -> bool:
        return key in self._data

    def remove(self, key: str):
        if key in self._data:
            del self._data[key]

    def clear(self):
        self._data.clear()

    # ---------------- DICT-LIKE ---------------- #

    def all(self) -> dict:
        return self._data.copy()

    def update(self, data: dict):
        self._data.update(data)

    # ---------------- DEBUG ---------------- #

    def dump(self):
        print("🧠 TestContext Data:")
        for k, v in self._data.items():
            print(f"   {k} = {v}")
