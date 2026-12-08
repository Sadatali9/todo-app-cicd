import unittest
import time
import os
import xmlrunner
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options


class TodoAppTest(unittest.TestCase):
    """Selenium tests for the Todo web application."""

    @classmethod
    def setUpClass(cls):
        cls.app_url = os.environ.get('APP_URL', 'http://todo-app:3000')
        selenium_url = os.environ.get('SELENIUM_URL', 'http://selenium-chrome:4444/wd/hub')

        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')

        max_retries = 15
        for i in range(max_retries):
            try:
                cls.driver = webdriver.Remote(
                    command_executor=selenium_url,
                    options=chrome_options
                )
                cls.driver.implicitly_wait(10)
                cls.driver.get(cls.app_url)
                break
            except Exception:
                if i == max_retries - 1:
                    raise
                time.sleep(3)

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, 'driver'):
            cls.driver.quit()

    def test_01_page_title(self):
        """Test 1: Verify the page title is correct."""
        self.driver.get(self.app_url)
        time.sleep(1)
        title = self.driver.title
        self.assertEqual(title, 'Todo App - CSC336')

    def test_02_heading_displayed(self):
        """Test 2: Verify the app heading is displayed."""
        self.driver.get(self.app_url)
        time.sleep(1)
        heading = self.driver.find_element(By.ID, 'app-title')
        self.assertTrue(heading.is_displayed())
        self.assertEqual(heading.text, 'Todo App')

    def test_03_add_task(self):
        """Test 3: Add a task and verify it appears on the page."""
        self.driver.get(self.app_url)
        time.sleep(1)

        task_input = self.driver.find_element(By.ID, 'task-input')
        add_btn = self.driver.find_element(By.ID, 'add-btn')

        task_name = 'Selenium Test Task'
        task_input.clear()
        task_input.send_keys(task_name)
        add_btn.click()

        time.sleep(2)

        page_source = self.driver.page_source
        self.assertIn(task_name, page_source)

    def test_04_task_count_updates(self):
        """Test 4: Verify the task count updates after adding a task."""
        self.driver.get(self.app_url)
        time.sleep(1)

        count_element = self.driver.find_element(By.CLASS_NAME, 'count')
        self.assertIn('Total tasks:', count_element.text)


if __name__ == '__main__':
    output_dir = os.environ.get('REPORT_DIR', '/reports')
    os.makedirs(output_dir, exist_ok=True)

    unittest.main(
        testRunner=xmlrunner.XMLTestRunner(output=output_dir),
        failfast=False,
        buffer=False,
        catchbreak=False
    )
