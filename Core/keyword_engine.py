import allure
import time
from Core.api_client import APIClient
import json


class KeywordEngine:

    def __init__(self, page, locator_map):
        self.page = page
        self.locators = locator_map
        self.api_client = APIClient()


    def perform(self, action, locator_key, test_data, take_screenshot):
        action = action.lower().strip()
        take_screenshot = take_screenshot.lower().strip()

        # ============================================================
        # LOCATOR-INDEPENDENT KEYWORDS
        # ============================================================

        if action == "open_url":
            self.page.goto(test_data)
            self._attach_step_screenshot(action, locator_key, take_screenshot)
            return

        if action == "assert_title":
            actual_title = self.page.title()
            assert test_data in actual_title, (
                f"Title assertion failed. Expected '{test_data}' in '{actual_title}'"
            )
            self._attach_step_screenshot(action, locator_key, take_screenshot)
            return

        if action == "assert_url":
            current_url = self.page.url
            assert test_data in current_url
            self._attach_step_screenshot(action, locator_key, take_screenshot)
            return

        if action == "wait":
            time.sleep(int(test_data))
            return

        if action == "open_new_tab":
            self.page = self.page.context.new_page()
            self.page.goto(test_data)
            self._attach_step_screenshot(action, locator_key, take_screenshot)
            return
        elif action == "call_api":
            # test_data format:
            # METHOD|URL|optional_json_payload
            parts = test_data.split("|")

            method = parts[0]
            url = parts[1]
            payload = json.loads(parts[2]) if len(parts) > 2 else None

            response = self.api_client.call(method, url, payload=payload)

            if response.status_code >= 400:
                raise AssertionError(
                    f"API call failed.\n"
                    f"Status: {response.status_code}\n"
                    f"Response: {response.text}"
                )
        elif action == "assert_api_status":
            expected_status = int(test_data)

            actual_status = self.api_client.last_response.status_code

            if actual_status != expected_status:
                raise AssertionError(
                    f"API status mismatch.\n"
                    f"Expected: {expected_status}\n"
                    f"Actual: {actual_status}"
                )
        elif action == "assert_api_json":
            # test_data format: key=value
            key, expected_value = test_data.split("=")

            actual_value = self.api_client.last_response.json().get(key)

            if str(actual_value) != expected_value:
                raise AssertionError(
                    f"API JSON assertion failed.\n"
                    f"Key: {key}\n"
                    f"Expected: {expected_value}\n"
                    f"Actual: {actual_value}"
                )

        # ============================================================
        # LOCATOR-DEPENDENT KEYWORDS
        # ============================================================

        if locator_key not in self.locators:
            raise Exception(f"Locator key '{locator_key}' not found in locator sheet")

        locator = self.locators[locator_key]

        if action == "click":
            self.page.click(locator)

        elif action == "enter":
            self.page.fill(locator, str(test_data))

        elif action == "select":
            self.page.select_option(locator, test_data)

        elif action == "hold":
            self.page.hover(locator)

        elif action == "assert":
            page_text = self.page.text_content(locator)
            assert test_data in page_text, (
                f"Assertion failed. Expected '{test_data}' in '{page_text}'"
            )

        elif action == "assert_visible":
            try:
                self.page.wait_for_selector(
                    locator,
                    state="visible",
                    timeout=10000
                )
            except Exception:
                raise AssertionError(
                    f"Element '{locator_key}' is not visible.\n"
                    f"Locator used: {locator}"
                )


        else:
            raise Exception(f"Unsupported keyword action: {action}")

        self._attach_step_screenshot(action, locator_key, take_screenshot)

    def _attach_step_screenshot(self, action, locator_key, take_screenshot):
        if take_screenshot == "yes":
            allure.attach(
                self.page.screenshot(),
                name=f"{action}_{locator_key}",
                attachment_type=allure.attachment_type.PNG
            )

    def capture_failure_screenshot(self):
        allure.attach(
            self.page.screenshot(),
            name="Failure Screenshot",
            attachment_type=allure.attachment_type.PNG
        )
