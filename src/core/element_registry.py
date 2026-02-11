class ElementRegistry:
    _registry = {}

    @classmethod
    def register(cls, element_name: str, locator):
        cls._registry[element_name] = locator

    @classmethod
    def get_first(cls, name: str):
        locators = cls._registry.get(name, [])
        return locators[0] if locators else None
    
    @classmethod 
    def get(cls, element_name: str):
        return cls._registry.get(element_name, [])

    @classmethod
    def all(cls):
        return cls._registry
    
    @classmethod
    def clear(cls):
        cls._registry = {}