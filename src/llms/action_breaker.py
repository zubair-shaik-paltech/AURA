#       4

from typing import Dict
from src.llms.llm_client import LLMClient
from src.utils.prompt_reader import PromptReader
from src.utils.json_utils import extract_json


class ActionBreaker:

    def __init__(self):
        prompt = PromptReader()
        self.ACTION_BREAKER_PROMPT = prompt.read("action breaker")

    def process(self, workflow: Dict) -> Dict:

        prompt = self.ACTION_BREAKER_PROMPT.replace("{{workflow}}", str(workflow))

        response = LLMClient.generate(
            prompt=prompt
        )

        classified = extract_json(response)

        return classified


if __name__=="__main__":
    from dotenv import load_dotenv
    load_dotenv()

    stage1 = ActionBreaker()

    workflows = [
        {
            "workflow_name":"Login",
            "workflow_status":"new",
            "workflow_description":"Login to the application with valid credentials",
            "preconditions":"User is on the login page https://www.saucedemo.com/",
            "steps":"Enter a valid username in the username field, enter a valid password in the password field, press the login button. If the username is empty, an error message 'Username is required' is displayed. If the password is empty, an error message 'Password is required' is displayed. If the credentials are invalid, an error message 'Username and password do not match any user in this service' is displayed.",
            "outcomes":"Login is successful, login fails due to empty username, login fails due to empty password, login fails due to invalid credentials",
            "postconditions":"User is navigated to the products page https://www.saucedemo.com/inventory.html if login is successful, error message is displayed if login fails"
        },
        {
            "workflow_name":"Add Product to Cart",
            "workflow_status":"new",
            "workflow_description":"Add a product to the cart",
            "preconditions":"User is on the products page https://www.saucedemo.com/inventory.html, product cards are visible",
            "steps":"Click on the add to cart button for a product, the add to cart button changes to a remove button, the product is added to the cart",
            "outcomes":"Product is added to cart successfully",
            "postconditions":"Product is added to the cart, remove button is visible for the added product"
        },
        {
            "workflow_name":"View Cart",
            "workflow_status":"new",
            "workflow_description":"View the products in the cart",
            "preconditions":"User is on the products page https://www.saucedemo.com/inventory.html, cart button is visible",
            "steps":"Click on the cart button, user is navigated to the your cart page https://www.saucedemo.com/cart.html",
            "outcomes":"Cart page is displayed with added products",
            "postconditions":"User is on the your cart page, added products are visible"
        },
        {
            "workflow_name":"Open Side Panel",
            "workflow_status":"new",
            "workflow_description":"Open the side panel",
            "preconditions":"User is on the products page https://www.saucedemo.com/inventory.html, hamburger menu is visible",
            "steps":"Click on the hamburger menu, side panel is opened",
            "outcomes":"Side panel is opened",
            "postconditions":"Side panel is visible with options All items, About, Logout, Reset app state"
        }
    ]

    for workflow in workflows:
        print(stage1.process(workflow))