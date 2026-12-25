"""Pytest Selenium Automated Test Case: Citizen Support Ticket Creation
Module: automation-tests/test_support_ticket.py
Run command:
    python -m pytest -v automation-tests/test_support_ticket.py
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


def find_visible_by_selector(d, wait, selector: str):
    """Finds a displayed and enabled element by CSS selector."""
    wait.until(lambda driver: any(el.is_displayed() for el in driver.find_elements(By.CSS_SELECTOR, selector)))
    for el in d.find_elements(By.CSS_SELECTOR, selector):
        if el.is_displayed() and el.is_enabled():
            return el
    raise RuntimeError(f"Visible element not found: {selector}")


class TestSupportTicket:
    def setup_method(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, 15)

    def teardown_method(self):
        if self.driver:
            self.driver.quit()

    def test_create_support_ticket(self):
        # 1. Login as Citizen
        self.driver.get("http://localhost:5173/login")
        email_el = find_visible_by_selector(self.driver, self.wait, "input[type='email']")
        email_el.clear()
        email_el.send_keys("citizen.anand@test.com")

        pwd_el = find_visible_by_selector(self.driver, self.wait, "input[type='password']")
        pwd_el.clear()
        pwd_el.send_keys("Password123!")

        submit_btn = find_visible_by_selector(self.driver, self.wait, "button[type='submit']")
        submit_btn.click()
        self.wait.until(lambda d: "/login" not in d.current_url)

        # 2. Navigate to /support
        self.driver.get("http://localhost:5173/support")
        self.wait.until(lambda d: any("Help & Support" in h.text for h in d.find_elements(By.TAG_NAME, "h1")))

        # 3. Click 'Contact Support'
        contact_btn = self.wait.until(
            lambda d: [b for b in d.find_elements(By.XPATH, "//button[.//h3[contains(text(), 'Contact Support')]]") if b.is_displayed()][0]
        )
        contact_btn.click()
        time.sleep(1.0)

        # 4. Fill in Subject & Description
        self.wait.until(lambda d: any("Raise a Support Ticket" in h.text for h in d.find_elements(By.TAG_NAME, "h2")))
        subject_input = self.driver.find_element(By.CSS_SELECTOR, "input[placeholder*='Brief description']")
        test_subject = f"Delivery Inquiry #{int(time.time())}"
        subject_input.send_keys(test_subject)

        desc_input = self.driver.find_element(By.CSS_SELECTOR, "textarea[placeholder*='detailed information']")
        desc_input.send_keys("Please clarify the expected document collection timeline from the centre.")

        # 5. Click Submit Ticket
        submit_ticket_btn = self.driver.find_element(By.XPATH, "//button[contains(., 'Submit Ticket')]")
        submit_ticket_btn.click()
        time.sleep(1.5)

        # 6. Verification: Open Contact Support view and assert ticket appears in Your Tickets
        contact_btn = self.wait.until(
            lambda d: [b for b in d.find_elements(By.XPATH, "//button[.//h3[contains(text(), 'Contact Support')]]") if b.is_displayed()][0]
        )
        contact_btn.click()
        time.sleep(1.0)

        self.wait.until(lambda d: any(test_subject in el.text for el in d.find_elements(By.CSS_SELECTOR, "div, span, button")))
        page_content = self.driver.page_source
        assert test_subject in page_content, f"Expected {test_subject} to be recorded in support tickets"
