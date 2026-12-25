"""Pytest Selenium Automated Test Case: Centre Staff Request Intake and Acceptance
Module: automation-tests/test_staff_intake.py
Run command:
    python -m pytest -v automation-tests/test_staff_intake.py
"""

import time
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def get_driver():
    """Returns headless Chrome driver (or Edge if Chrome unavailable)."""
    try:
        chrome_options = ChromeOptions()
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--window-size=1280,800")
        chrome_options.add_argument("--disable-notifications")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        return webdriver.Chrome(options=chrome_options)
    except Exception:
        edge_options = EdgeOptions()
        edge_options.add_argument("--headless=new")
        edge_options.add_argument("--window-size=1280,800")
        return webdriver.Edge(options=edge_options)


def find_button_with_text(d, text: str):
    """Finds an interactable button containing specific text."""
    btns = [b for b in d.find_elements(By.XPATH, f"//button[contains(., \"{text}\")]") if b.is_displayed() and b.is_enabled()]
    return btns[0] if btns else False


def find_visible_by_selector(d, wait, selector: str):
    """Finds a displayed and enabled element by CSS selector."""
    wait.until(lambda driver: any(el.is_displayed() for el in driver.find_elements(By.CSS_SELECTOR, selector)))
    for el in d.find_elements(By.CSS_SELECTOR, selector):
        if el.is_displayed() and el.is_enabled():
            return el
    raise RuntimeError(f"Visible element not found: {selector}")


class TestStaffIntake:
    def setup_method(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, 15)

    def teardown_method(self):
        if self.driver:
            self.driver.quit()

    def test_staff_accept_request(self):
        # 1. Login as Centre Employee
        self.driver.get("http://localhost:5173/login")
        email_el = find_visible_by_selector(self.driver, self.wait, "input[type='email']")
        email_el.clear()
        email_el.send_keys("employee1.koovappally@akshaya.test")

        pwd_el = find_visible_by_selector(self.driver, self.wait, "input[type='password']")
        pwd_el.clear()
        pwd_el.send_keys("Password123!")

        submit_btn = find_visible_by_selector(self.driver, self.wait, "button[type='submit']")
        submit_btn.click()
        self.wait.until(lambda d: "/login" not in d.current_url)

        # 2. Navigate to Requests Queue filtered for WAITING_FOR_CENTRE
        self.driver.get("http://localhost:5173/employee/requests?status=WAITING_FOR_CENTRE")
        self.wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "tbody tr")) > 0)

        # 3. Open first incoming request
        rows = self.driver.find_elements(By.CSS_SELECTOR, "tbody tr")
        assert len(rows) > 0, "No incoming requests found in centre intake queue"
        rows[0].click()

        # 4. In Request Workspace, locate and click 'Accept and start review'
        self.wait.until(lambda d: "/employee/requests/" in d.current_url)
        accept_btn = self.wait.until(lambda d: find_button_with_text(d, "Accept and start review"))
        accept_btn.click()

        # 5. Verification: Ensure request state successfully transitions to UNDER_REVIEW
        self.wait.until(
            lambda d: any(
                "review started" in el.text.lower() or "under review" in el.text.lower()
                for el in d.find_elements(By.CSS_SELECTOR, "div, span")
            )
        )
        time.sleep(1.0)

        # Assertion: Validate that employee workspace displays Under Review or action notice
        page_text = self.driver.page_source.lower()
        assert "under review" in page_text or "review started" in page_text, "Failed to verify transition to UNDER_REVIEW"
