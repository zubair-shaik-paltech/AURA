from matplotlib.dviread import Page
from src.core.element_registry import ElementRegistry
from src.core.tool_registry import ToolRegistry
from src.tools.selenium_tools import SeleniumTools
from src.engine.page_loader import PageLoader
from src.engine.locator_resolver import LocatorResolver

def register_framework_tools(selenium_tools: SeleniumTools):

    # navigations / browser actions
    ToolRegistry.register("BROWSER_SESSION_ACTIVE", selenium_tools.is_browser_session_active)
    ToolRegistry.register("OPEN_URL", selenium_tools.open_url)
    ToolRegistry.register("REFRESH_PAGE", selenium_tools.refresh_page)
    ToolRegistry.register("GO_BACK", selenium_tools.go_back)
    ToolRegistry.register("GO_FORWARD", selenium_tools.go_forward)
    ToolRegistry.register("CLOSE_BROWSER", selenium_tools.close_browser)
    ToolRegistry.register("QUIT_BROWSER", selenium_tools.quit_browser)
    ToolRegistry.register("SWITCH_TO_TAB", selenium_tools.switch_to_tab)
    ToolRegistry.register("SWITCH_TO_FRAME", selenium_tools.switch_to_frame)
    ToolRegistry.register("SWITCH_TO_DEFAULT_CONTENT", selenium_tools.switch_to_default_content)
    ToolRegistry.register("MAXIMIZE_WINDOW", selenium_tools.maximize_window)
    ToolRegistry.register("SET_WINDOW_SIZE", selenium_tools.set_window_size)

    # basic actions
    ToolRegistry.register("CLICK", selenium_tools.click)
    ToolRegistry.register("DOUBLE_CLICK", selenium_tools.double_click)
    ToolRegistry.register("RIGHT_CLICK", selenium_tools.right_click)
    ToolRegistry.register("HOVER", selenium_tools.hover)
    ToolRegistry.register("TYPE", selenium_tools.type_text)
    ToolRegistry.register("CLEAR_TEXT", selenium_tools.clear_text)
    ToolRegistry.register("SUBMIT", selenium_tools.submit)
    ToolRegistry.register("PRESS_KEY", selenium_tools.press_key)
    ToolRegistry.register("CHECK_CHECKBOX", selenium_tools.check_checkbox)
    ToolRegistry.register("CHECK_CHECKBOX", selenium_tools.check_checkbox)

    ToolRegistry.register("SCROLL_TO_ELEMENT", selenium_tools.scroll_to_element)
    ToolRegistry.register("SCROLL_BY", selenium_tools.scroll_by)
    ToolRegistry.register("SCROLL_ELEMENT_BY", selenium_tools.scroll_element_by)
    ToolRegistry.register("SCROLL_UP", selenium_tools.scroll_up)
    ToolRegistry.register("SCROLL_DOWN", selenium_tools.scroll_down)
    ToolRegistry.register("SCROLL_UNTIL_ELEMENT_FOUND", selenium_tools.scroll_until_element_found)
    ToolRegistry.register("DRAG_AND_DROP", selenium_tools.drag_and_drop)
    ToolRegistry.register("UPLOAD_FILE", selenium_tools.upload_file)
    ToolRegistry.register("FOCUS", selenium_tools.focus)
    ToolRegistry.register("BLUR", selenium_tools.blur)

    ToolRegistry.register("SELECT_DROPDOWN_BY_TEXT", selenium_tools.select_dropdown_by_text)
    ToolRegistry.register("SELECT_DROPDOWN_BY_INDEX", selenium_tools.select_dropdown_by_index)
    ToolRegistry.register("SELECT_DROPDOWN_BY_VALUE", selenium_tools.select_dropdown_by_value)
    ToolRegistry.register("SELECT_DROPDOWN", selenium_tools.select_dropdown)

    ToolRegistry.register("GET_TEXT", selenium_tools.get_text)
    ToolRegistry.register("GET_VALUE", selenium_tools.get_value)

    # ------------------ VALIDATIONS ------------------ #

    ToolRegistry.register("HAS_ELEMENT", selenium_tools.has_element) # takes element (from page)
    ToolRegistry.register("HAS_NO_ELEMENT", selenium_tools.has_no_element)
    ToolRegistry.register("HAS_TEXT", selenium_tools.has_text)
    ToolRegistry.register("HAS_NO_TEXT", selenium_tools.has_no_text)
    ToolRegistry.register("TEXT_EQUALS", selenium_tools.text_equals)
    ToolRegistry.register("TEXT_NOT_EQUALS", selenium_tools.text_not_equals)
    ToolRegistry.register("TEXT_CONTAINS", selenium_tools.text_contains)
    ToolRegistry.register("TEXT_NOT_CONTAINS", selenium_tools.text_not_contains)
    ToolRegistry.register("TEXT_PRESENT", selenium_tools.text_present)
    ToolRegistry.register("TEXT_NOT_PRESENT", selenium_tools.text_not_present)
    ToolRegistry.register("IS_VISIBLE", selenium_tools.is_visible)
    ToolRegistry.register("IS_NOT_VISIBLE", selenium_tools.is_not_visible)
    ToolRegistry.register("IS_ENABLED", selenium_tools.is_enabled)
    ToolRegistry.register("IS_DISABLED", selenium_tools.is_disabled)
    ToolRegistry.register("IS_SELECTED", selenium_tools.is_selected)
    ToolRegistry.register("IS_NOT_SELECTED", selenium_tools.is_not_selected)
    ToolRegistry.register("VALUE_EQUALS", selenium_tools.value_equals)
    ToolRegistry.register("VALUE_NOT_EQUALS", selenium_tools.value_not_equals)
    ToolRegistry.register("ATTRIBUTE_EQUALS", selenium_tools.attribute_equals)
    ToolRegistry.register("ATTRIBUTE_NOT_EQUALS", selenium_tools.attribute_not_equals)
    ToolRegistry.register("ELEMENT_COUNT_EQUALS", selenium_tools.element_count_equals)
    ToolRegistry.register("ELEMENT_COUNT_NOT_EQUALS", selenium_tools.element_count_not_equals)
    ToolRegistry.register("ELEMENT_COUNT_GREATER_THAN", selenium_tools.element_count_greater_than)
    ToolRegistry.register("ELEMENT_COUNT_LESSER_THAN", selenium_tools.element_count_lesser_than)
    ToolRegistry.register("IS_PRESENT", selenium_tools.is_present)
    ToolRegistry.register("IS_NOT_PRESENT", selenium_tools.is_not_present)
    ToolRegistry.register("URL_CONTAINS", selenium_tools.url_contains)
    ToolRegistry.register("URL_NOT_CONTAINS", selenium_tools.url_not_contains)
    ToolRegistry.register("PAGE_TITLE_CONTAINS", selenium_tools.page_title_contains)
    ToolRegistry.register("PAGE_TITLE_NOT_CONTAINS", selenium_tools.page_title_not_contains)

    # ------------------ WAITS ------------------ #

    ToolRegistry.register("WAIT", selenium_tools.wait)
    ToolRegistry.register("WAIT_UNTIL_ELEMENT_DISPLAYED", selenium_tools.wait_until_element_displayed)
    ToolRegistry.register("WAIT_UNTIL_ELEMENT_DISAPPEARED", selenium_tools.wait_until_element_disappeared)
    ToolRegistry.register("WAIT_FOR_ELEMENT_VISIBLE", selenium_tools._wait_for_element_visible)
    ToolRegistry.register("WAIT_FOR_ELEMENT_CLICKABLE", selenium_tools.wait_for_element_clickable)
    ToolRegistry.register("WAIT_FOR_TEXT_PRESENT", selenium_tools.wait_for_text_present)

    # ------------------ JS Action --------------- #

    ToolRegistry.register("JS_CLICK", selenium_tools.js_click)

    # ------------------ ALERTS ------------------ #

    ToolRegistry.register("ACCEPT_ALERT", selenium_tools.accept_alert)
    ToolRegistry.register("DISMISS_ALERT", selenium_tools.dismiss_alert)
    ToolRegistry.register("ALERT_TEXT_CONTAINS", selenium_tools.alert_text_contains)



def load_user_plugins():
    import data.custom_conditions   # user file

def load_all_element_locator(page_loader: PageLoader,
                            locator_resolver: LocatorResolver,
                            selenium_tools: SeleniumTools):
    pages = page_loader.get_all_pages()
    for page_name in pages:
        page = page_loader.get_page(page_name)
        elements = page.get("elements", [])
        for element, value in elements.items():
            try:
                # ToDo: change this to locator_resolver validation which also remvoes dead locators from list, and if list is empty then call resolver to generate new
                locator = selenium_tools.has_element(value.get("locator")) 
            except:
                locator = locator_resolver.resolve(element, page_name)
            ElementRegistry.register(element, locator)

        
def bootstrap_frameworks(selenium_tools: SeleniumTools,
                        page_loader: PageLoader,
                        locator_resolver: LocatorResolver):
    register_framework_tools(selenium_tools)
    load_user_plugins()
    load_all_element_locator(page_loader, locator_resolver, selenium_tools)