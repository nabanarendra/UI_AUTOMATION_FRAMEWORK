import pandas as pd


class ExcelReader:
    """
    Handles all Excel interactions:
    - Test suite files (sheet = test case)
    - Locator files (sheet = locator group)
    """

    # --------------------------------------------------------
    # Get all sheet names (used as test case names)
    # --------------------------------------------------------
    def get_testcase_names(self, path):
        xl = pd.ExcelFile(path)
        return xl.sheet_names

    # --------------------------------------------------------
    # Read one test case sheet (each row = one step)
    # --------------------------------------------------------
    def read_testcase_steps(self, path, testcase_name):
        df = pd.read_excel(path, sheet_name=testcase_name)
        df = df.fillna("N/A")
        return df.to_dict(orient="records")

    # --------------------------------------------------------
    # Read locator sheet and return key → value mapping
    # --------------------------------------------------------
    def read_locators(self, locator_path, locator_sheet):
        """
        Locator Excel format:
        | locator_key | locator_value |
        """
        df = pd.read_excel(locator_path, sheet_name=locator_sheet)
        df = df.fillna("")

        locator_map = {}

        for _, row in df.iterrows():
            key = str(row[0]).strip()
            value = str(row[1]).strip()
            if key:
                locator_map[key] = value

        return locator_map
