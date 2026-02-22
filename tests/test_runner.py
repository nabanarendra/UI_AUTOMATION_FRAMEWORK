import os
import pytest
import yaml
import allure

from Core.driver_factory import DriverFactory
from Core.excel_reader import ExcelReader
from Core.keyword_engine import KeywordEngine


# Resolve framework root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ------------------------------------------------------------
# Utility: apply suite-level config overrides from __config__
# ------------------------------------------------------------
def apply_suite_overrides(config: dict, excel: ExcelReader, suite_path: str):
    sheet_names = excel.get_testcase_names(suite_path)
    if "__config__" not in sheet_names:
        return

    overrides = excel.read_testcase_steps(suite_path, "__config__")
    for row in overrides:
        key_path = row.get("key")
        value = row.get("value")
        if not key_path:
            continue

        keys = key_path.split(".")
        ref = config
        for k in keys[:-1]:
            ref = ref.setdefault(k, {})
        ref[keys[-1]] = value


# ------------------------------------------------------------
# Utility: execute a step with retry support
# ------------------------------------------------------------
def execute_step_with_retry(engine, action, locator_key, test_data, take_screenshot, retry_count):
    last_exception = None

    for attempt in range(1, retry_count + 1):
        try:
            engine.perform(
                action,
                locator_key,
                test_data,
                take_screenshot
            )
            return  # success

        except Exception as e:
            last_exception = e
            if attempt < retry_count:
                continue

    raise last_exception


# ------------------------------------------------------------
# Main test
# ------------------------------------------------------------
def test_data_driven():

    # ---------------- CONFIG ----------------
    config_path = os.path.join(BASE_DIR, "Config", "config.yaml")
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    excel = ExcelReader()

    # ---------------- SUITE FILES ----------------
    suite_files = config.get("framework", {}).get("suites", [])
    if not suite_files:
        pytest.fail("No suite files defined in config.yaml")

    locators_path = os.path.join(BASE_DIR, "Data", "locators.xlsx")

    retry_count = int(config.get("execution", {}).get("step_retry_count", 1))
    screenshot_on_failure = config.get("report", {}).get("screenshot_on_failure", True)

    # ---------------- LOOP SUITES ----------------
    for suite_file in suite_files:

        suite_path = os.path.join(BASE_DIR, "Data", suite_file)
        if not os.path.exists(suite_path):
            pytest.fail(f"Suite file not found: {suite_path}")

        apply_suite_overrides(config, excel, suite_path)

        testcase_names = excel.get_testcase_names(suite_path)

        pw = browser = context = page = None

        try:
            pw, browser, context, page = DriverFactory(config).create_driver()

            # ---------------- LOOP TEST CASES ----------------
            for testcase in testcase_names:

                if testcase == "__config__":
                    continue

                # ✅ ONE Allure node per test case
                with allure.step(f"TEST CASE: {testcase}"):

                    allure.dynamic.description(
                        f"Executing test case from Excel sheet: {testcase}"
                    )

                    steps = excel.read_testcase_steps(suite_path, testcase)

                    for step in steps:

                        if step.get("run_status", "").strip().lower() != "yes":
                            continue

                        action = step.get("action", "").strip()
                        locator_key = step.get("locator_key", "").strip()
                        test_data = step.get("test_data", "").strip()
                        take_screenshot = step.get("take_screenshot", "").strip()
                        locator_sheet = step.get("locator_lookup", "").strip()

                        if test_data.upper() == "N/A":
                            test_data = ""

                        locators = excel.read_locators(locators_path, locator_sheet)
                        engine = KeywordEngine(page, locators)

                        try:
                            execute_step_with_retry(
                                engine,
                                action,
                                locator_key,
                                test_data,
                                take_screenshot,
                                retry_count
                            )

                        except Exception as e:
                            # ---------------- FAILURE DIAGNOSTICS ----------------
                            if screenshot_on_failure:
                                engine.capture_failure_screenshot()

                            failure_details = (
                                f"TEST CASE        : {testcase}\n"
                                f"FAILED STEP      : {step.get('step_description')}\n"
                                f"ACTION           : {action}\n"
                                f"LOCATOR KEY      : {locator_key}\n"
                                f"TEST DATA        : {test_data}\n"
                                f"ERROR            : {repr(e)}"
                            )

                            allure.attach(
                                failure_details,
                                name="Failure Details",
                                attachment_type=allure.attachment_type.TEXT
                            )

                            allure.attach(
                                page.content(),
                                name="DOM Snapshot",
                                attachment_type=allure.attachment_type.HTML
                            )

                            raise

        finally:
            if context:
                context.close()
            if browser:
                browser.close()
            if pw:
                pw.stop()
