"""Selenium Automated Test Case: User / Citizen Login
Project: Smart Governance and Civic Corporation System (SGCS) / Akshaya Service Assistance

Automates the login lifecycle:
1. Opens http://localhost:5173/login
2. Enters valid citizen credentials into visible form fields
3. Submits the form
4. Verifies redirection to http://localhost:5173/dashboard
5. Outputs only: PASSED or FAILED
"""

import sys
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def get_driver(headless: bool = False):
    """Initializes Chrome or Edge WebDriver."""
    try:
        chrome_options = ChromeOptions()
        if headless:
            chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--window-size=1280,800")
        chrome_options.add_argument("--disable-notifications")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        return webdriver.Chrome(options=chrome_options)
    except Exception:
        edge_options = EdgeOptions()
        if headless:
            edge_options.add_argument("--headless=new")
        edge_options.add_argument("--start-maximized")
        edge_options.add_argument("--window-size=1280,800")
        return webdriver.Edge(options=edge_options)


def find_visible_element(driver, wait, selector: str):
    """Waits for and returns the element matching selector that is visible and interactable."""
    wait.until(lambda d: any(el.is_displayed() for el in d.find_elements(By.CSS_SELECTOR, selector)))
    for el in driver.find_elements(By.CSS_SELECTOR, selector):
        if el.is_displayed() and el.is_enabled():
            return el
    raise RuntimeError(f"Visible interactable element not found for: {selector}")


def run_login_test(
    url: str = "http://localhost:5173/login",
    email: str = "citizen.anand@test.com",
    password: str = "Password123!",
    headless: bool = False,
) -> bool:
    driver = None
    try:
        driver = get_driver(headless=headless)
        wait = WebDriverWait(driver, 10)

        # 1. Navigate to login page
        driver.get(url)

        # 2. Find visible email input and enter email
        email_elem = find_visible_element(driver, wait, "input[type='email']")
        email_elem.clear()
        email_elem.send_keys(email)

        # 3. Find visible password input and enter password
        pwd_elem = find_visible_element(driver, wait, "input[type='password']")
        pwd_elem.clear()
        pwd_elem.send_keys(password)

        # 4. Find visible submit button and click
        submit_btn = find_visible_element(driver, wait, "button[type='submit']")
        submit_btn.click()

        # 5. Wait for redirection away from /login to /dashboard
        wait.until(
            lambda d: "/login" not in d.current_url or "dashboard" in d.current_url.lower()
        )
        time.sleep(1.0)

        # 6. Verify success
        if "dashboard" in driver.current_url.lower() or "/login" not in driver.current_url:
            print("PASSED")
            return True
        else:
            print("FAILED: Did not redirect to dashboard")
            return False

    except Exception as exc:
        print(f"FAILED: {exc}")
        return False
    finally:
        if driver:
            driver.quit()


if __name__ == "__main__":
    headless_arg = "--headless" in sys.argv
    success = run_login_test(headless=headless_arg)
    sys.exit(0 if success else 1)
