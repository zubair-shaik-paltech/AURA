from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.keys import Keys
import time

from src.engine.locator_resolver import LocatorResolver

class SeleniumTools:
    def __init__(self, driver: WebDriver, locator_resolver: LocatorResolver, default_timeout=10):
        self.driver = driver
        self.locator_resolver = locator_resolver
        self.default_timeout = default_timeout

    # ---------------- NAVIGATINOS/BROWSER ACTIONS ---------------- #

    def is_browser_session_active(self, condition) -> bool:
        try:
            print("---- BROWSER DEBUG ----")
            print("Driver object id     :", id(self.driver))
            print("Session ID           :", self.driver.session_id)
            print("Window Handle        :", self.driver.current_window_handle)
            print("Current URL          :", self.driver.current_url)
            print("-----------------------")
            self.driver.current_url
            return True
        except Exception:
            return False

    def open_url(self, condition: dict):
        url = condition.get("value")
        if not url:
            raise ValueError("OPEN_URL requires 'value' in condition dict")
        self.driver.get(url)

    def refresh_page(self, condition: dict):
        self.driver.refresh()

    def go_back(self, condition: dict):
        self.driver.back()

    def go_forward(self, condition: dict):
        self.driver.forward()

    def close_browser(self, condition: dict):
        self.driver.close()

    def quit_browser(self, condition: dict):
        self.driver.quit()

    def switch_to_tab(self, condition: dict):
        value = condition.get("value")

        handles = self.driver.window_handles

        if value == "last":
            self.driver.switch_to.window(handles[-1])
        elif isinstance(value, int):
            if value >= len(handles):
                raise IndexError(f"Tab index {value} out of range")
            self.driver.switch_to.window(handles[value])
        else:
            raise ValueError("SWITCH_TO_TAB requires index (int) or 'last' as value")
        
    def switch_to_frame(self, condition: dict):
        frame = condition.get("value")
        if not frame:
            raise ValueError("SWITCH_TO_FRAME requires 'value' (frame name, id, or index)")
        self.driver.switch_to.frame(frame)

    def switch_to_default_content(self, condition: dict):
        self.driver.switch_to.default_content()

    def maximize_window(self, condition: dict):
        self.driver.maximize_window()

    def set_window_size(self, condition: dict):
        value = condition.get("value")
        if not value:
            raise ValueError("SET_WINDOW_SIZE requires 'value' like '1200,800'")

        try:
            width, height = map(int, value.split(","))
        except Exception:
            raise ValueError("SET_WINDOW_SIZE value must be in 'width,height' format")

        self.driver.set_window_size(width, height)

# ------------------ BASIC INTERACTIONS ------------------ #

    def click(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)
        element.click()


    def double_click(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)
        ActionChains(self.driver).double_click(element).perform()


    def right_click(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)
        ActionChains(self.driver).context_click(element).perform()


    def hover(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)
        ActionChains(self.driver).move_to_element(element).perform()


    # ------------------ TEXT INPUT ------------------ #

    def type_text(self, condition: dict):
        locator = condition.get("target")
        value = condition.get("value", "")
        element = self._wait_for_element_visible(locator)
        element.clear()
        element.send_keys(value)


    def clear_text(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)
        element.clear()


    def submit(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)
        element.submit()


    def press_key(self, condition: dict):
        key = condition.get("value")
        if not key:
            raise ValueError("PRESS_KEY requires 'value' like ENTER, TAB, ESC")

        active = self.driver.switch_to.active_element
        active.send_keys(getattr(Keys, key))

    def check_checkbox(self, condition: dict):
        element = self._wait_for_element_present(condition)
        if not element.is_selected():
            element.click()


    def uncheck_checkbox(self, condition: dict):
        element = self._wait_for_element_present(condition)
        if element.is_selected():
            element.click()


    # ------------------ SCROLL ------------------ #

    def scroll_to_element(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)


    def scroll_by(self, condition: dict):
        value = condition.get("value")
        if not value:
            raise ValueError("SCROLL_BY requires 'value' like '0,300'")

        try:
            x, y = map(int, value.split(","))
        except Exception:
            raise ValueError("SCROLL_BY value must be in 'x,y' format")

        self.driver.execute_script(f"window.scrollBy({x}, {y});")

    def scroll_element_by(self, condition: dict):
        locator = condition.get("target")
        value = condition.get("value")  # expected pixels, optional

        element = self._wait_for_element_visible(locator)

        # Default scroll amount (approx 5–6 lines)
        scroll_amount = int(value) if value else 150

        self.driver.execute_script(
            "arguments[0].scrollTop = arguments[0].scrollTop + arguments[1];",
            element,
            scroll_amount
        )

    def scroll_up(self, condition: dict):
        self.driver.execute_script("window.scrollTo(0, 0);")

    def scroll_down(self, condition: dict):
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

    def scroll_until_element_found(self, condition: dict):
        locator = self.locator_resolver.parse_locator(condition.get("target"))
        max_scrolls = condition.get("value", 10)
        last_height = self.driver.execute_script("return document.body.scrollHeight")

        for _ in range(max_scrolls):
            try:
                element = self.driver.find_element(*locator)
                return element
            except NoSuchElementException:
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height

        raise NoSuchElementException(f"Element not found after scrolling: {locator}")


    # ------------------ DRAG & DROP ------------------ #

    def drag_and_drop(self, condition: dict):
        source_locator = condition.get("target")
        destination_locator = condition.get("value")

        if not source_locator or not destination_locator:
            raise ValueError("DRAG_AND_DROP requires 'target' (source) and 'value' (destination)")

        source = self._wait_for_element_visible(source_locator)
        destination = self._wait_for_element_visible(destination_locator)

        ActionChains(self.driver).drag_and_drop(source, destination).perform()


    # ------------------ FILE UPLOAD ------------------ #

    def upload_file(self, condition: dict):
        locator = condition.get("target")
        file_path = condition.get("value")

        if not file_path:
            raise ValueError("UPLOAD_FILE requires file path in 'value'")

        element = self._wait_for_element_visible(locator)
        element.send_keys(file_path)


    # ------------------ FOCUS / BLUR ------------------ #

    def focus(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)
        self.driver.execute_script("arguments[0].focus();", element)


    def blur(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)
        self.driver.execute_script("arguments[0].blur();", element)

    # ================== DROPDOWN SELECTS =====================

    def select_dropdown_by_text(self, condition: dict):
        locator = condition.get("target")
        value = condition.get("value")

        if not value:
            raise ValueError("SELECT_DROPDOWN_BY_TEXT requires 'value'")

        element = self._wait_for_element_visible(locator)
        Select(element).select_by_visible_text(value)


    def select_dropdown_by_index(self, condition: dict):
        locator = condition.get("target")
        value = condition.get("value")

        if value is None:
            raise ValueError("SELECT_DROPDOWN_BY_INDEX requires 'value'")

        element = self._wait_for_element_visible(locator)
        Select(element).select_by_index(int(value))


    def select_dropdown_by_value(self, condition: dict):
        locator = condition.get("target")
        value = condition.get("value")

        if not value:
            raise ValueError("SELECT_DROPDOWN_BY_VALUE requires 'value'")

        element = self._wait_for_element_visible(locator)
        Select(element).select_by_value(value)


    def select_dropdown(self, condition: dict):
        """
        Generic handler:
        - if value is digit → index
        - else try value attribute
        - else fallback to visible text
        """
        locator = condition.get("target")
        value = condition.get("value")

        if value is None:
            raise ValueError("SELECT_DROPDOWN requires 'value'")

        element = self._wait_for_element_visible(locator)
        select = Select(element)

        try:
            if str(value).isdigit():
                select.select_by_index(int(value))
            else:
                try:
                    select.select_by_value(value)
                except:
                    select.select_by_visible_text(value)
        except Exception as e:
            raise AssertionError(f"Unable to select '{value}' in dropdown '{locator}' → {e}")
        
    # ================== TEXT / value GETTER =========================

    def get_text(self, condition: dict) -> str:
        """
        Returns visible text of the given element.
        condition example:
        {
            "action": "GET_TEXT",
            "target": "error_message"
        }
        """
        target = condition.get("target")
        if not target:
            raise ValueError("GET_TEXT requires 'target' in condition")

        element = self._wait_for_element_visible(target)

        text = element.text
        return text.strip()
    
    def get_value(self, condition: dict) -> str:
        """
        Returns attribute value of the given element.
        condition example:
        {
            "action": "GET_VALUE",
            "target": "error_message",
            "value": "name"
        }
        """
        locator = condition.get("target")
        attribute = condition.get("value")

        if not attribute:
            raise Exception("GET_VALUE requires an attribute name in 'value'")

        element = self._wait_for_element_visible(locator)
        actual = element.get_attribute(attribute)

        # Attribute not found
        if actual is None:
            raise Exception(f"Attribute '{attribute}' not found on element '{locator}'")

        return actual.strip()

    # ================== ELEMENT PRESENCE =====================

    def has_element(self, condition: dict):
        locator = condition.get("value")
        by_locator = self.locator_resolver.parse_locator(locator)

        try:
            self.driver.find_element(*by_locator)
        except NoSuchElementException:
            raise AssertionError(f"Expected element '{locator}' to be present, but it was NOT found")
        return True

    def has_no_element(self, condition: dict):
        locator = condition.get("value")
        by_locator = self.locator_resolver.parse_locator(locator)

        elements = self.driver.find_elements(*by_locator)
        if elements:
            raise AssertionError(f"Expected NO element '{locator}', but it WAS found")
        return True

    # ================== TEXT VALIDATIONS =====================

    def has_text(self, condition: dict):
        """
        Element has any non-empty text
        """
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)

        if not element.text.strip():
            raise AssertionError(f"Expected element '{locator}' to have text, but it was EMPTY")
        return True


    def has_no_text(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)

        if element.text.strip():
            raise AssertionError(f"Expected element '{locator}' to have NO text, but found: '{element.text}'")
        return True


    def text_equals(self, condition: dict):
        locator = condition.get("target")
        expected = condition.get("value", "")

        element = self._wait_for_element_visible(locator)
        actual = element.text.strip()

        if actual != expected.strip():
            raise AssertionError(f"TEXT_EQUALS failed for '{locator}'. Expected: '{expected}', Actual: '{actual}'")
        return True


    def text_not_equals(self, condition: dict):
        locator = condition.get("target")
        expected = condition.get("value", "")

        element = self._wait_for_element_visible(locator)
        actual = element.text.strip()

        if actual == expected.strip():
            raise AssertionError(f"TEXT_NOT_EQUALS failed for '{locator}'. Text should NOT be '{expected}'")
        return True


    def text_contains(self, condition: dict):
        locator = condition.get("target")
        expected = condition.get("value", "")

        element = self._wait_for_element_visible(locator)
        actual = element.text

        if expected not in actual:
            raise AssertionError(f"TEXT_CONTAINS failed for '{locator}'. Expected '{expected}' in '{actual}'")
        return True


    def text_not_contains(self, condition: dict):
        locator = condition.get("target")
        expected = condition.get("value", "")

        element = self._wait_for_element_visible(locator)
        actual = element.text

        if expected in actual:
            raise AssertionError(f"TEXT_NOT_CONTAINS failed for '{locator}'. Found '{expected}' in '{actual}'")
        return True


    # ================== PAGE LEVEL TEXT ======================

    def text_present(self, condition: dict):
        """
        Checks if given text exists anywhere in DOM
        """
        expected = condition.get("value")

        if not expected:
            raise ValueError("TEXT_PRESENT requires 'value'")

        if expected not in self.driver.page_source:
            raise AssertionError(f"Expected text '{expected}' to be present in page, but it was NOT found")
        return True


    def text_not_present(self, condition: dict):
        expected = condition.get("value")

        if not expected:
            raise ValueError("TEXT_NOT_PRESENT requires 'value'")

        if expected in self.driver.page_source:
            raise AssertionError(f"Expected text '{expected}' to NOT be present in page, but it WAS found")
        return True


    # ================== STATE VALIDATIONS ====================

    def is_visible(self, condition: dict):
        locator = condition.get("target")
        try:
            element = self._wait_for_element_visible(locator)
            if not element.is_displayed():
                raise AssertionError(f"Element '{locator}' is NOT visible")
        except TimeoutException:
            raise AssertionError(f"Element '{locator}' is NOT visible")
        return True


    def is_not_visible(self, condition: dict):
        locator = condition.get("target")
        by_locator = self.locator_resolver.parse_locator(locator)

        try:
            WebDriverWait(self.driver, 3).until(EC.visibility_of_element_located(by_locator))
            raise AssertionError(f"Element '{locator}' is visible, but expected NOT visible")
        except TimeoutException:
            pass  # correct behaviour
        return True


    def is_enabled(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)

        if not element.is_enabled():
            raise AssertionError(f"Element '{locator}' is NOT enabled")
        return True


    def is_disabled(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)

        if element.is_enabled():
            raise AssertionError(f"Element '{locator}' is enabled, but expected DISABLED")
        return True


    def is_selected(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)

        if not element.is_selected():
            raise AssertionError(f"Element '{locator}' is NOT selected")
        return True


    def is_not_selected(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_visible(locator)

        if element.is_selected():
            raise AssertionError(f"Element '{locator}' is selected, but expected NOT selected")
        return True

    # ================== ATTRIBUTE / VALUE ====================

    def value_equals(self, condition: dict):
        locator = condition.get("target")
        expected = condition.get("value", "")

        element = self._wait_for_element_visible(locator)
        actual = element.get_attribute("value")

        if actual != expected:
            raise AssertionError(f"VALUE_EQUALS failed for '{locator}'. Expected '{expected}', got '{actual}'")
        return True


    def value_not_equals(self, condition: dict):
        locator = condition.get("target")
        expected = condition.get("value", "")

        element = self._wait_for_element_visible(locator)
        actual = element.get_attribute("value")

        if actual == expected:
            raise AssertionError(f"VALUE_NOT_EQUALS failed for '{locator}'. Value should NOT be '{expected}'")
        return True


    def attribute_equals(self, condition: dict):
        locator = condition.get("target")
        attr = condition.get("attribute")
        expected = condition.get("value")

        if not attr:
            raise ValueError("ATTRIBUTE_EQUALS requires 'attribute'")

        element = self._wait_for_element_visible(locator)
        actual = element.get_attribute(attr)

        if actual != expected:
            raise AssertionError(f"ATTRIBUTE_EQUALS failed for '{locator}'. {attr}='{actual}', expected '{expected}'")
        return True


    def attribute_not_equals(self, condition: dict):
        locator = condition.get("target")
        attr = condition.get("attribute")
        expected = condition.get("value")

        if not attr:
            raise ValueError("ATTRIBUTE_NOT_EQUALS requires 'attribute'")

        element = self._wait_for_element_visible(locator)
        actual = element.get_attribute(attr)

        if actual == expected:
            raise AssertionError(f"ATTRIBUTE_NOT_EQUALS failed for '{locator}'. {attr} should NOT be '{expected}'")
        return True

    # ================== COUNT VALIDATION =====================

    def element_count_equals(self, condition: dict):
        locator = condition.get("target")
        expected = int(condition.get("value"))

        by_locator = self.locator_resolver.parse_locator(locator)
        elements = self.driver.find_elements(*by_locator)

        if len(elements) != expected:
            raise AssertionError(f"ELEMENT_COUNT_EQUALS failed for '{locator}'. Expected {expected}, got {len(elements)}")
        return True


    def element_count_not_equals(self, condition: dict):
        locator = condition.get("target")
        expected = int(condition.get("value"))

        by_locator = self.locator_resolver.parse_locator(locator)
        elements = self.driver.find_elements(*by_locator)

        if len(elements) == expected:
            raise AssertionError(f"ELEMENT_COUNT_NOT_EQUALS failed for '{locator}'. Count should NOT be {expected}")
        return True
        
    def element_count_greater_than(self, condition: dict):
        locator = condition.get("target")
        expected = int(condition.get("value"))

        by_locator = self._resolve_locator(locator)
        elements = self.driver.find_elements(*by_locator)

        if len(elements) <= expected:
            raise AssertionError(
                f"ELEMENT_COUNT_GREATER_THAN failed for '{locator}'. "
                f"Expected > {expected}, but found {len(elements)}"
            )
        return True


    def element_count_lesser_than(self, condition: dict):
        locator = condition.get("target")
        expected = int(condition.get("value"))

        by_locator = self._resolve_locator(locator)
        elements = self.driver.find_elements(*by_locator)

        if len(elements) >= expected:
            raise AssertionError(
                f"ELEMENT_COUNT_LESSER_THAN failed for '{locator}'. "
                f"Expected < {expected}, but found {len(elements)}"
            )
        return True

    # ---------------- PRESENCE CHECK ---------------- #

    def is_present(self, condition: dict):
        """
        Assert element exists in DOM (no visibility check)
        """
        locator = condition.get("target")
        by_locator = self._resolve_locator(locator)

        try:
            self.driver.find_element(*by_locator)
        except NoSuchElementException:
            raise AssertionError(f"IS_PRESENT failed. Element '{locator}' is NOT present in DOM")
        return True


    def is_not_present(self, condition: dict):
        """
        Negative counterpart – assert element does NOT exist in DOM
        """
        locator = condition.get("target")
        by_locator = self._resolve_locator(locator)

        elements = self.driver.find_elements(*by_locator)
        if elements:
            raise AssertionError(f"IS_NOT_PRESENT failed. Element '{locator}' IS present in DOM")
        return True
    
    # ---------------- URL/TITLE ---------------- #

    def url_contains(self, condition: dict):
        expected = condition.get("value", "")

        actual = self.driver.current_url
        if expected not in actual:
            raise AssertionError(
                f"URL_CONTAINS failed. Expected '{expected}' in URL, but got '{actual}'"
            )
        return True


    def url_not_contains(self, condition: dict):
        expected = condition.get("value", "")

        actual = self.driver.current_url
        if expected in actual:
            raise AssertionError(
                f"URL_NOT_CONTAINS failed. URL should NOT contain '{expected}', but got '{actual}'"
            )
        return True


    def page_title_contains(self, condition: dict):
        expected = condition.get("value", "")

        actual = self.driver.title
        if expected not in actual:
            raise AssertionError(
                f"PAGE_TITLE_CONTAINS failed. Expected '{expected}' in title, but got '{actual}'"
            )
        return True


    def page_title_not_contains(self, condition: dict):
        expected = condition.get("value", "")

        actual = self.driver.title
        if expected in actual:
            raise AssertionError(
                f"PAGE_TITLE_NOT_CONTAINS failed. Title should NOT contain '{expected}', but got '{actual}'"
            )
        return True


    # ---------------- WAIT ACTIONS ---------------- #

    def wait(self, condition: dict):
        time.sleep(int(condition.get("value", 10)))

    def wait_until_element_displayed(self, condition: dict):
        locator = self.locator_resolver.parse_locator(condition.get("target"))
        timeout = int(condition.get("value", 0))
        timeout = timeout or self.default_timeout
        WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located(locator)
        )

    def wait_until_element_disappeared(self,  condition: dict):
        locator = self.locator_resolver.parse_locator(condition.get("target"))
        timeout = int(condition.get("value"), 0)
        timeout = timeout or self.default_timeout
        WebDriverWait(self.driver, timeout).until(
            EC.invisibility_of_element_located(locator)
        )

    def wait_for_element_clickable(self, condition: dict):
        locator = condition.get("target")
        timeout = int(condition.get("value", self.default_timeout))

        by_locator = self._resolve_locator(locator)

        try:
            WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable(by_locator)
            )
        except TimeoutException:
            raise AssertionError(f"WAIT_FOR_ELEMENT_CLICKABLE failed. Element '{locator}' not clickable in {timeout}s")


    def wait_for_text_present(self, condition: dict):
        expected = int(condition.get("value"), 0)
        timeout = int(condition.get("timeout", self.default_timeout))

        if not expected:
            raise ValueError("WAIT_FOR_TEXT_PRESENT requires 'value'")

        try:
            WebDriverWait(self.driver, timeout).until(
                EC.text_to_be_present_in_element((By.TAG_NAME, "body"), expected)
            )
        except TimeoutException:
            raise AssertionError(
                f"WAIT_FOR_TEXT_PRESENT failed. Text '{expected}' not found in DOM within {timeout}s"
            )

    # ----------------------- Alerts -------------------

    def accept_alert(self, condition: dict):
        try:
            self.driver.switch_to.alert.accept()
        except Exception:
            raise AssertionError("ACCEPT_ALERT failed. No alert present to accept")

    def dismiss_alert(self, condition: dict):
        try:
            self.driver.switch_to.alert.dismiss()
        except Exception:
            raise AssertionError("DISMISS_ALERT failed. No alert present to dismiss")

    def alert_text_contains(self, condition: dict):
        expected = condition.get("value", "")

        try:
            alert = self.driver.switch_to.alert
            actual = alert.text
            if expected not in actual:
                raise AssertionError(
                    f"ALERT_TEXT_CONTAINS failed. Expected '{expected}' in alert text, but got '{actual}'"
                )
        except Exception:
            raise AssertionError("ALERT_TEXT_CONTAINS failed. No alert present")
        return True

    # ----------------------- js action -------------------

    def js_click(self, condition: dict):
        locator = condition.get("target")
        element = self._wait_for_element_present(locator)
        self.driver.execute_script("arguments[0].click();", element)

    # ---------------- PRIVATE HELPERS ---------------- #

    def _wait_for_element_visible(self, locator: str, timeout=None):
        timeout = timeout or self.default_timeout
        by_locator = self.locator_resolver.parse_locator(locator)

        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located(by_locator)
        )

    def _wait_for_element_present(self, locator: str, timeout=None):
        timeout = timeout or self.default_timeout
        by_locator = self.locator_resolver.parse_locator(locator)
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located(by_locator)
        )

    
if __name__ == "__main__":
    from .browser_manager import BrowserManager
    # from .src.tools.selenium_tools import SeleniumTools
    from selenium.webdriver.common.by import By

    manager = BrowserManager()
    driver = manager.start_browser()

    tools = SeleniumTools(driver)

    tools.open_url("https://www.saucedemo.com/")
    tools.type_text((By.ID, "user-name"), "standard_user")
    tools.type_text((By.ID, "password"), "secret_sauce")
    tools.click((By.ID, "login-button"))

    tools.wait(3)

    manager.quit_browser()
