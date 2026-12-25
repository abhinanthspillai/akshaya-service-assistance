"""Pytest Selenium Automated Test Case: Service Request Creation and Dispatch to Centre Staff
Module: automation-tests/test_service_request.py
Run command:
    python -m pytest -v automation-tests/test_service_request.py
"""

import os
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


class TestServiceRequest:
    def setup_method(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, 15)

        # Ensure valid sample PDF file exists
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.test_pdf = os.path.join(base_dir, "sample_test_doc.pdf")
        with open(self.test_pdf, "wb") as f:
            f.write(
                b"%PDF-1.4 1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj "
                b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj "
                b"3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Parent 2 0 R/Resources<<>>>>endobj "
                b"xref 0 4 0000000000 65535 f 0000000009 00000 n 0000000052 00000 n "
                b"0000000101 00000 n trailer<</Size 4/Root 1 0 R>>startxref 178 %%EOF"
            )

    def teardown_method(self):
        if self.driver:
            self.driver.quit()

    def test_create_and_send_request_to_staff(self):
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

        # 2. Navigate to Birth Certificate service request flow
        self.driver.get("http://localhost:5173/services/6a17f36d-8a5b-4c3e-ae52-c0043a0d4bee/request")

        # 3. Step 1: Review Requirements & Continue
        ack_btn = self.wait.until(lambda d: find_button_with_text(d, "Acknowledge"))
        ack_btn.click()
        time.sleep(1.0)

        # 4. Step 2: Confirm Centre
        cen_btn = self.wait.until(lambda d: find_button_with_text(d, "Confirm Centre"))
        cen_btn.click()
        time.sleep(1.0)

        # 5. Step 3: Attach required PDF document
        file_input = self.wait.until(lambda d: d.find_element(By.CSS_SELECTOR, "input[type='file']"))
        file_input.send_keys(self.test_pdf)
        time.sleep(1.0)

        up_btn = self.wait.until(lambda d: find_button_with_text(d, "Upload and continue"))
        up_btn.click()

        # 6. Step 4: Wait for Review step to render and submit to Centre Staff
        self.wait.until(lambda d: any("Review & Submit" in h.text for h in d.find_elements(By.TAG_NAME, "h2")))
        time.sleep(1.0)

        submit_btn = self.wait.until(lambda d: find_button_with_text(d, "Submit Request"))
        submit_btn.click()

        # 7. Verification: Redirects to /requests/:id with request dispatched to centre staff
        self.wait.until(lambda d: "/requests/" in d.current_url and "/services/" not in d.current_url)
        time.sleep(1.0)

        assert "/requests/" in self.driver.current_url, f"Expected submission URL, got: {self.driver.current_url}"
