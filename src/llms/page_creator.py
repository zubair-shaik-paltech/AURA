#      2

from typing import Dict, List
from src.llms.llm_client import LLMClient
from src.utils.normalizers import chunk_list
from src.utils.json_utils import extract_json
from src.utils.prompt_reader import PromptReader
from src.utils.text_helper import to_upper_snake_case


class PageCreator:

    def __init__(self):
        prompt = PromptReader()
        self.ELEMENT_GENERATOR_PROMPT = prompt.read("element generator")
        self.VALIDATION_GENERATOR_PROMPT = prompt.read("validation generator")

    def element_generator(self, elements: List) -> Dict:

        chunks = list(chunk_list(elements, 30))

        all_elements = {}

        for chunk in chunks:
            prompt = self.ELEMENT_GENERATOR_PROMPT.replace("{{elements}}", str(chunk))

            response = LLMClient.generate(
                prompt=prompt
            )

            new_elements = extract_json(response)
            all_elements.update(new_elements['elements'])

        return all_elements
    
    def page_validations_generator(self, validations: List, elements: List):

        prompt = self.VALIDATION_GENERATOR_PROMPT.replace("{{page_validations}}", str(validations)).replace("{{available_elements}}", str(elements))

        response = LLMClient.generate(
            prompt=prompt
        )

        validations = extract_json(response)

        return validations
        

    def process(self, pages: List) -> List:

        page_templates = []

        for page in pages:
            page_template = {}

            elements = self.element_generator(page['elements'])
            validations = self.page_validations_generator(page['page_validations'], elements.keys())

            page_template['page_name'] = to_upper_snake_case(page['page'])
            page_template['page_description'] = page['page_description']
            page_template['page_url'] = page["page_url"]
            page_template['page_identity_rules'] = validations
            page_template['elements'] = elements
            page_template['next_possible_pages'] = page['next_possible_pages']

            page_templates.append(page_template)

        return page_templates


if __name__=="__main__":
    import json
    from dotenv import load_dotenv
    load_dotenv()
    
    stage1 = PageCreator()

    text = [
      {
         "page":"Login Page",
         "page_description":"Page for user login",
         "page_url":"https://www.saucedemo.com/",
         "elements":[
            {
               "element_name":"username_input",
               "element_description":"input field for username",
               "mandatory":True
            },
            {
               "element_name":"password_input",
               "element_description":"input field for password",
               "mandatory":True
            },
            {
               "element_name":"login_button",
               "element_description":"button to submit login credentials",
               "mandatory":True
            },
            {
               "element_name":"username_error_message",
               "element_description":"error message for empty username",
               "mandatory":False
            },
            {
               "element_name":"password_error_message",
               "element_description":"error message for empty password",
               "mandatory":False
            },
            {
               "element_name":"invalid_credentials_error_message",
               "element_description":"error message for invalid login credentials",
               "mandatory":False
            }
         ],
         "page_validations":[
            "login button is present"
         ],
         "next_possible_pages":[
            "Products Page"
         ]
      },
      {
         "page":"Products Page",
         "page_description":"Page displaying available products",
         "page_url":"https://www.saucedemo.com/inventory.html",
         "elements":[
            {
               "element_name":"products_title",
               "element_description":"title of the products page",
               "mandatory":True
            },
            {
               "element_name":"product_card",
               "element_description":"card representing a product",
               "mandatory":True
            },
            {
               "element_name":"product_image",
               "element_description":"image of the product",
               "mandatory":True
            },
            {
               "element_name":"product_title",
               "element_description":"title of the product",
               "mandatory":True
            },
            {
               "element_name":"product_description",
               "element_description":"description of the product",
               "mandatory":True
            },
            {
               "element_name":"product_price",
               "element_description":"price of the product",
               "mandatory":True
            },
            {
               "element_name":"add_to_cart_button",
               "element_description":"button to add product to cart",
               "mandatory":True
            },
            {
               "element_name":"remove_from_cart_button",
               "element_description":"button to remove product from cart",
               "mandatory":False
            },
            {
               "element_name":"cart_button",
               "element_description":"button to navigate to cart page",
               "mandatory":True
            },
            {
               "element_name":"hamburger_menu",
               "element_description":"menu to open side panel",
               "mandatory":True
            }
         ],
         "page_validations":[
            "products title is present"
         ],
         "next_possible_pages":[
            "Your Cart Page"
         ]
      },
      {
         "page":"Your Cart Page",
         "page_description":"Page displaying products in the cart",
         "page_url":"https://www.saucedemo.com/cart.html",
         "elements":[
            {
               "element_name":"cart_products",
               "element_description":"list of products in the cart",
               "mandatory":True
            }
         ],
         "page_validations":[
            "cart products are present"
         ],
         "next_possible_pages":[
            
         ]
      }
   ]

    print(stage1.process(text))