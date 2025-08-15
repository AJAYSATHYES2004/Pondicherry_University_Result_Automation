from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from bs4 import BeautifulSoup
import time

class WordChecker:
    def __init__(self, browser='chrome'):
        self.driver = self._get_driver(browser)

    def _get_driver(self, browser):
        if browser.lower() == 'chrome':
            service = ChromeService(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service)
        elif browser.lower() == 'firefox':
            service = FirefoxService(GeckoDriverManager().install())
            driver = webdriver.Firefox(service=service)
        else:
            raise ValueError("Unsupported browser.")
        return driver

    def get_webpage_source(self, url, retries=10, delay=2):
        attempt = 0
        while attempt < retries:
            try:
                self.driver.get(url)
                return self.driver.page_source
            except Exception as e:
                print(f"Attempt {attempt+1} failed: {e}")
                attempt += 1
                time.sleep(delay)
        return ""

    def check_result_status(self, html):
        soup = BeautifulSoup(html, 'html.parser')
        text = soup.get_text()

        if 'Invalid Register number / No Results found' in text:
            return 'invalid'

        if 'FAIL' in text or 'Fail' in text:
            return 'fail'

        for td in soup.find_all('td'):
            if td.text.strip() == '000':
                return 'fail'

        return 'pass'

    def check_word_in_webpage(self, url, word):
        html = self.get_webpage_source(url)
        return word in html

    def close_driver(self):
        self.driver.quit()
