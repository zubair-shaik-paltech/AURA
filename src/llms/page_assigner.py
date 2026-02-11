#       6.1

from typing import Dict, List
from src.llms.llm_client import LLMClient
from src.utils.json_utils import extract_json
from src.utils.prompt_reader import PromptReader


class PageAssigner:

    def __init__(self):
        prompt = PromptReader()
        self.PAGE_ASSIGNER_PROMPT = prompt.read("page assigner")

    def process(self, workflow: Dict, pages: List) -> Dict:

        prompt = self.PAGE_ASSIGNER_PROMPT.replace("{{workflow}}", str(workflow)).replace("{{pages}}", str(pages))

        response = LLMClient.generate(
            prompt=prompt
        )

        classified = extract_json(response)

        return classified


if __name__=="__main__":
    from dotenv import load_dotenv
    load_dotenv()

    stage2 = PageAssigner()

    workflows = [
        {
            "workflow_name":"Login",
            "workflow_status":"new",
            "workflow_description":"Login to the application with valid credentials",
            "preconditions":[
                "User is on the login page https://www.saucedemo.com/"
            ],
            "steps":[
                "Enter a valid username in the username field",
                "Enter a valid password in the password field",
                "Press the login button",
                "If the username is empty, an error message 'Username is required' is displayed",
                "If the password is empty, an error message 'Password is required' is displayed",
                "If the credentials are invalid, an error message 'Username and password do not match any user in this service' is displayed"
            ],
            'outcomes': [
                'login_is_successful:user is on products page',
                "login_fails_due_to_empty_username:error message 'Username is required' is displayed on login page", 
                "login_fails_due_to_empty_password:error message 'Password is required' is displayed on login page", 
                "login_fails_due_to_invalid_credentials:error message 'Username and password do not match any user in this service' is displayed on login page"
            ],
            "postconditions":[
                "User is navigated to the products page https://www.saucedemo.com/inventory.html if login is successful",
                "Error message is displayed if login fails"
            ]
        },
        {
            "workflow_name":"Add Product to Cart",
            "workflow_status":"new",
            "workflow_description":"Add a product to the cart",
            "preconditions":[
                "User is on the products page https://www.saucedemo.com/inventory.html",
                "product cards are visible"
            ],
            "steps":[
                "Click on the add to cart button for a product",
                "the add to cart button changes to a remove button",
                "the product is added to the cart"
            ],
            "outcomes": [
                'product_added_to_cart:user is navigated to your cart page with the added product'
            ],
            "postconditions":[
                "Product is added to the cart",
                "remove button is visible for the added product"
            ]
        },
        {
            "workflow_name":"View Cart",
            "workflow_status":"new",
            "workflow_description":"View the products in the cart",
            "preconditions":[
                "User is on the products page https://www.saucedemo.com/inventory.html",
                "cart button is visible"
            ],
            "steps":[
                "Click on the cart button",
                "user is navigated to the your cart page https://www.saucedemo.com/cart.html"
            ],
            "outcomes":[
                "cart_page_displayed:cart page is displayed with added products"
            ],
            "postconditions":[
                "User is on the your cart page",
                "added products are visible"
            ]
        },
        {
            "workflow_name":"Open Side Panel",
            "workflow_status":"new",
            "workflow_description":"Open the side panel",
            "preconditions":[
                "User is on the products page https://www.saucedemo.com/inventory.html",
                "hamburger menu is visible"
            ],
            "steps":[
                "Click on the hamburger menu",
                "side panel is opened"
            ],
            "outcomes":[
                "side_panel_is_opened:side panel is opened with options All items, About, Logout, Reset app state"
            ],
            "postconditions":[
                "Side panel is visible with options All items, About, Logout, Reset app state"
            ]
        }
    ]

    pages = [{'page_name': 'LOGIN_PAGE', 'page_description': 'Page for user login'}, {'page_name': 'PRODUCTS_PAGE', 'page_description': 'Page displaying available products'}, {'page_name': 'YOUR_CART_PAGE', 'page_description': 'Page displaying products in the cart'}]

    for workflow in workflows:
        print(stage2.process(workflow,pages))