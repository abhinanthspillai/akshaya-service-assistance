"""Pytest Selenium Automated Test Case: User Registration
Module: automation-tests/test_register.py
Run command:
    python -m pytest -v automation-tests/test_register.py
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


def find_visible_elements(driver, wait, selector: str):
    """Waits for and returns all elements matching selector that are displayed."""
    wait.until(lambda d: any(el.is_displayed() for el in d.find_elements(By.CSS_SELECTOR, selector)))
    return [el for el in driver.find_elements(By.CSS_SELECTOR, selector) if el.is_displayed() and el.is_enabled()]


class TestRegister:
    def setup_method(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, 10)

    def teardown_method(self):
        if self.driver:
            self.driver.quit()

    def test_register(self):
        url = "http://localhost:5173/register"
        full_name = "Rahul Sharma"
        test_email = f"rahul.sharma.{int(time.time())}@example.com"
        password = "Citizen@123"

        # Step 1: Navigate to registration page
        self.driver.get(url)
        assert "register" in self.driver.current_url or "Sahaya" in self.driver.title or len(self.driver.find_elements(By.TAG_NAME, "form")) > 0

        # Step 2: Enter valid full name into visible field
        name_inputs = find_visible_elements(self.driver, self.wait, "input[type='text']")
        assert len(name_inputs) > 0, "Full Name input field not found"
        name_inputs[0].clear()
        name_inputs[0].send_keys(full_name)

        # Step 3: Enter valid email address into visible field
        email_inputs = find_visible_elements(self.driver, self.wait, "input[type='email']")
        assert len(email_inputs) > 0, "Email input field not found"
        email_inputs[0].clear()
        email_inputs[0].send_keys(test_email)

        # Step 4: Enter valid password & confirm password into visible fields
        pwd_inputs = find_visible_elements(self.driver, self.wait, "input[type='password']")
        assert len(pwd_inputs) >= 2, "Password and Confirm Password input fields not found"
        pwd_inputs[0].clear()
        pwd_inputs[0].send_keys(password)
        pwd_inputs[1].clear()
        pwd_inputs[1].send_keys(password)

        # Step 5: Click on Submit / Create Account button
        submit_buttons = find_visible_elements(self.driver, self.wait, "button[type='submit']")
        assert len(submit_buttons) > 0, "Submit button not found"
        submit_buttons[0].click()

        # Step 6: Wait for registration redirect to /login
        self.wait.until(lambda d: "/login" in d.current_url)
        time.sleep(1.0)

        # Assertion: Verify user is successfully redirected to login page upon registration
        assert "/login" in self.driver.current_url, f"Expected redirect to /login, but URL is {self.driver.current_url}"
