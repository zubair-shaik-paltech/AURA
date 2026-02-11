#       5

from typing import Dict, List
from src.llms.llm_client import LLMClient
from src.utils.json_utils import extract_json
from src.utils.prompt_reader import PromptReader


class OutcomeFormatter:

    def __init__(self):
        prompt = PromptReader()
        self.OUTCOME_FORMATTER_PROMPT = prompt.read("outcome formatter")

    def process(self, outcomes: List, requirements: str) -> Dict:

        prompt = self.OUTCOME_FORMATTER_PROMPT.replace("{{outcomes}}", str(outcomes)).replace("{{requirements}}", str(requirements))

        response = LLMClient.generate(
            prompt=prompt
        )

        classified = extract_json(response)

        return classified


if __name__=="__main__":
    from dotenv import load_dotenv
    load_dotenv()

    stage2 = OutcomeFormatter()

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
            "outcomes":[
                "Login is successful",
                "Login fails due to empty username",
                "Login fails due to empty password",
                "Login fails due to invalid credentials"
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
            "outcomes":[
                "Product is added to cart successfully"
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
                "Cart page is displayed with added products"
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
                "Side panel is opened"
            ],
            "postconditions":[
                "Side panel is visible with options All items, About, Logout, Reset app state"
            ]
        }
    ]

    with open("data/requirements/login.txt", "r") as f:
        text = f.read()

        for workflow in workflows:
            print(stage2.process(workflow['outcomes'], text))