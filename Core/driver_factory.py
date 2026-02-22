from playwright.sync_api import sync_playwright

class DriverFactory:
    def __init__(self, config):
        self.config = config

    def create_driver(self):
        pw = sync_playwright().start()
        browser_type = self.config['browser']['name']

        browser = getattr(pw, browser_type).launch(
            headless=self.config['browser']['headless']
        )

        context = browser.new_context(
            viewport={
                "width": self.config["browser"]["window_width"],
                "height": self.config["browser"]["window_height"]
            }
        )

        page = context.new_page()
        return pw, browser, context, page
