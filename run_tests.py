import subprocess
import os
import shutil
import sys
from datetime import datetime
import zipfile


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ALLURE_RESULTS = os.path.join(BASE_DIR, "allure-results")
ALLURE_REPORT = os.path.join(BASE_DIR, "allure-report")
TEST_PATH = os.path.join(BASE_DIR, "tests")

HTML_REPORT_DIR = os.path.join(BASE_DIR, "html-report")
os.makedirs(HTML_REPORT_DIR, exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M")
HTML_REPORT = os.path.join(
    HTML_REPORT_DIR,
    f"pytest_report_{timestamp}.html"
)

ARCHIVE_DIR = os.path.join(BASE_DIR, "report-archives")
os.makedirs(ARCHIVE_DIR, exist_ok=True)

ALLURE_ZIP = os.path.join(
    ARCHIVE_DIR,
    f"allure-report_{timestamp}.zip"
)


# ------------------------------------------------------------
# Run pytest (never stop report generation)
# ------------------------------------------------------------
def run_pytest():
    print("Running pytest...")

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        TEST_PATH,
        "--alluredir",
        ALLURE_RESULTS,
        "--html",
        HTML_REPORT,
        "--self-contained-html"
    ]

    result = subprocess.run(cmd, cwd=BASE_DIR)

    print("Pytest execution finished.")
    print(f"Pytest HTML report: {HTML_REPORT}")

    return result.returncode


# ------------------------------------------------------------
# Generate Allure report
# ------------------------------------------------------------
def generate_allure_report():
    print("Generating Allure report...")

    if os.path.exists(ALLURE_REPORT):
        shutil.rmtree(ALLURE_REPORT)

    subprocess.run(
        f'allure generate "{ALLURE_RESULTS}" -o "{ALLURE_REPORT}" --clean',
        shell=True,
        check=True
    )

    print("Allure report generated.")


# ------------------------------------------------------------
# Zip Allure report for sharing
# ------------------------------------------------------------
def zip_allure_report():
    print("Zipping Allure report for sharing...")

    with zipfile.ZipFile(ALLURE_ZIP, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(ALLURE_REPORT):
            for file in files:
                full_path = os.path.join(root, file)
                relative_path = os.path.relpath(full_path, ALLURE_REPORT)
                zipf.write(full_path, relative_path)

    print("Allure report archive created:")
    print(f"  {ALLURE_ZIP}")


# ------------------------------------------------------------
# MAIN
# ------------------------------------------------------------
if __name__ == "__main__":

    pytest_exit_code = 0

    try:
        pytest_exit_code = run_pytest()
    finally:
        # ALWAYS generate and archive reports
        try:
            generate_allure_report()
            zip_allure_report()
        except Exception as report_error:
            print(f"Report generation failed: {report_error}")

    sys.exit(pytest_exit_code)
