from src.llms.page_creator import PageCreator
from src.llms.requirement_parser import RequirementParser

class PageGenerator:

    def __init__(self):
        self.requirement_parser = RequirementParser()
        self.page_generator = PageCreator()

    def create_pages(self, requirements):
        
        raw_pages = self.requirement_parser.process(requirements)
        
        pages = self.page_generator.process(raw_pages['pages'])

        return pages