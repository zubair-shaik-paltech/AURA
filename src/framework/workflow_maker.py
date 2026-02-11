import os
from pathlib import Path

from src.core.app_settings import load_app_settings

from src.agents.page_generator import PageGenerator
from src.agents.workflow_generator import WorkflowGenerator
from src.utils.file_handlers import read_text_file, write_json_file

app_settings = load_app_settings()

page_generator = PageGenerator()
workflow_generator = WorkflowGenerator()

requirement_paths = app_settings.paths.requirements_dir

for file in os.listdir(requirement_paths):
    file_path = Path(requirement_paths) / file

    requirements = read_text_file(file_path)
    
    # pages = page_generator.create_pages(requirements)
    pages = [{'page_name': 'LOGIN_PAGE', 'page_description': 'Page for user login', 'page_url': 'https://www.saucedemo.com/', 'page_identity_rules': {'all_must_be_true': [{'type': 'HAS_ELEMENT', 'value': 'login_button', 'description': 'The page contains a login button', 'mandatory': True}]}, 'elements': {'username_input': {'type': 'input', 'description': 'Input field for username', 'locator': [], 'mandatory': True}, 'password_input': {'type': 'input', 'description': 'Input field for password', 'locator': [], 'mandatory': True}, 'login_button': {'type': 'button', 'description': 'Button to submit login credentials', 'locator': [], 'mandatory': True}, 'username_error_message': {'type': 'text', 'description': 'Error message for empty username', 'locator': [], 'mandatory': False}, 'password_error_message': {'type': 'text', 'description': 'Error message for empty password', 'locator': [], 'mandatory': False}, 'invalid_credentials_error_message': {'type': 'text', 'description': 'Error message for invalid credentials', 'locator': [], 'mandatory': False}}, 'next_possible_pages': ['Products Page']}, {'page_name': 'PRODUCTS_PAGE', 'page_description': 'Page displaying available products', 'page_url': 'https://www.saucedemo.com/inventory.html', 'page_identity_rules': {'all_must_be_true': [{'type': 'TEXT_PRESENT', 'value': 'products title', 'description': "Validate that the 'products title' is present on the page", 'mandatory': True}]}, 'elements': {'products_title': {'type': 'text', 'description': 'Title of the products page', 'locator': [], 'mandatory': True}, 'product_card': {'type': 'div', 'description': 'Container for product information', 'locator': [], 'mandatory': True}, 'product_image': {'type': 'image', 'description': 'Image of the product', 'locator': [], 'mandatory': True}, 'product_title': {'type': 'text', 'description': 'Title of the product', 'locator': [], 'mandatory': True}, 'product_description': {'type': 'text', 'description': 'Description of the product', 'locator': [], 'mandatory': True}, 'product_price': {'type': 'text', 'description': 'Price of the product', 'locator': [], 'mandatory': True}, 'add_to_cart_button': {'type': 'button', 'description': 'Button to add product to cart', 'locator': [], 'mandatory': True}, 'remove_from_cart_button': {'type': 'button', 'description': 'Button to remove product from cart', 'locator': [], 'mandatory': False}, 'cart_button': {'type': 'button', 'description': 'Button to navigate to cart page', 'locator': [], 'mandatory': True}, 'hamburger_menu': {'type': 'button', 'description': 'Menu to open side panel', 'locator': [], 'mandatory': True}}, 'next_possible_pages': ['Your Cart Page']}, {'page_name': 'YOUR_CART_PAGE', 'page_description': 'Page displaying products in cart', 'page_url': 'https://www.saucedemo.com/cart.html', 'page_identity_rules': {'all_must_be_true': [{'type': 'HAS_ELEMENT', 'value': 'cart_products', 'description': 'Cart products are present on the page', 'mandatory': True}]}, 'elements': {'cart_products': {'type': 'list', 'description': 'List of products in cart for automation verification', 'locator': [], 'mandatory': True}}, 'next_possible_pages': []}, {'page_name': 'SIDE_PANEL', 'page_description': 'Panel with options for navigation', 'page_url': '', 'page_identity_rules': {'all_must_be_true': [{'type': 'TEXT_PRESENT', 'value': 'all items option', 'description': "Validate that 'all items option' text is present on the page", 'mandatory': True}]}, 'elements': {'all_items_option': {'type': 'link', 'description': 'Navigate to all items page', 'locator': [], 'mandatory': True}, 'about_option': {'type': 'link', 'description': 'Navigate to about page', 'locator': [], 'mandatory': True}, 'logout_option': {'type': 'button', 'description': 'Logout of the application', 'locator': [], 'mandatory': True}, 'reset_app_state_option': {'type': 'button', 'description': 'Reset application state', 'locator': [], 'mandatory': True}}, 'next_possible_pages': []}]
    workflows = workflow_generator.create_workflows(requirements, pages)

    # pages_path = app_settings.paths.pages_dir
    # for page in pages:
    #     page_file_path = Path(pages_path) / page['page_name'].lower() + ".json"
    #     write_json_file(page_file_path)

    # workflows_path = app_settings.paths.workflows_dir
    # for workflow in workflows:
    #     workflow_file_path = Path(workflows_path) / workflow['workflow_name'].lower() + ".json"
    #     write_json_file(workflow_file_path)