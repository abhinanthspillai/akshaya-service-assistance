"""Pytest Selenium Automated Test Case: User Login
Module: automation-tests/test_login.py
Run command:
    python -m pytest -v automation-tests/test_login.py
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


def find_visible_element(driver, wait, selector: str):
    """Waits for and returns the element matching selector that is displayed and interactable."""
    wait.until(lambda d: any(el.is_displayed() for el in d.find_elements(By.CSS_SELECTOR, selector)))
    for el in driver.find_elements(By.CSS_SELECTOR, selector):
        if el.is_displayed() and el.is_enabled():
            return el
    raise RuntimeError(f"Visible interactable element not found for: {selector}")


class TestLogin:
    def setup_method(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, 10)

    def teardown_method(self):
        if self.driver:
            self.driver.quit()

    def test_login(self):
        url = "http://localhost:5173/login"
        email = "citizen.anand@test.com"
        password = "Password123!"

        # Step 1: Navigate to login page
        self.driver.get(url)

        # Step 2: Enter valid email into visible field
        email_elem = find_visible_element(self.driver, self.wait, "input[type='email']")
        email_elem.clear()
        email_elem.send_keys(email)

        # Step 3: Enter valid password into visible field
        pwd_elem = find_visible_element(self.driver, self.wait, "input[type='password']")
        pwd_elem.clear()
        pwd_elem.send_keys(password)

        # Step 4: Click submit button
        submit_btn = find_visible_element(self.driver, self.wait, "button[type='submit']")
        submit_btn.click()

        # Step 5: Wait for redirection away from /login to /dashboard
        self.wait.until(
            lambda d: "/login" not in d.current_url or "dashboard" in d.current_url.lower()
        )
        time.sleep(1.0)

        # Assertion: Verify user is on the dashboard
        assert "/login" not in self.driver.current_url, f"Expected redirect away from login, but URL is {self.driver.current_url}"
        assert "dashboard" in self.driver.current_url.lower(), f"Expected dashboard in URL, got {self.driver.current_url}"
