from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import os
import base64
import time
import sys
import subprocess

# Chrome options for completely headless and silent operation
chrome_options = Options()
chrome_options.add_argument("--headless=new")  # New headless mode (better performance)
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--ignore-certificate-errors")
chrome_options.add_argument("--disable-extensions")
chrome_options.add_argument("--disable-usb")  # Disable USB device detection
chrome_options.add_argument("--disable-logging")

# SilentService class to hide the console window of ChromeDriver
class SilentService(ChromeService):
    def start(self):
        self.log_file = subprocess.DEVNULL
        self.process = subprocess.Popen(
            [self.path] + self.command_line_args(),
            env=self.env,
            stdout=self.log_file,
            stderr=self.log_file,
            stdin=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW  # This hides the driver console window
        )

# Function to save current page as a PDF via Chrome DevTools Protocol (CDP)
def save_as_pdf(driver, file_path):
    response = driver.execute_cdp_cmd("Page.printToPDF", {
        'paperWidth': 8.27,
        'paperHeight': 11.69,
        'marginTop': 0.4,
        'marginBottom': 0.4,
        'marginLeft': 0.4,
        'marginRight': 0.4,
        'printBackground': True
    })
    pdf_data = base64.b64decode(response['data'])
    with open(file_path, 'wb') as file:
        file.write(pdf_data)

# Function to inject a watermark image into the webpage
def inject_watermark(driver, watermark_path):
    with open(watermark_path, "rb") as img_file:
        b64_string = base64.b64encode(img_file.read()).decode()
    js = f"""
    (function(){{
        var img = document.createElement('img');
        img.src = "data:image/png;base64,{b64_string}";
        img.style.position = 'fixed';
        img.style.right = '20px';
        img.style.bottom = '20px';
        img.style.width = '120px';
        img.style.opacity = '0.35';
        img.style.zIndex = '9999';
        img.style.pointerEvents = 'none';
        document.body.appendChild(img);
    }})();
    """
    driver.execute_script(js)

# Helper to resolve resource paths (works with PyInstaller too)
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Main class handling the automation
class AutoPrint:
    def __init__(self, save_folder):
        self.save_folder = save_folder
        if not os.path.exists(save_folder):
            os.makedirs(save_folder)

    def auto_print(self, url, doc_number):
        try:
            # Setup silent ChromeDriver service
            service = SilentService(executable_path=ChromeDriverManager().install())

            # Launch WebDriver
            driver = webdriver.Chrome(service=service, options=chrome_options)

            # Load target URL
            driver.get(url)
            WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(2)

            # Inject watermark image
            watermark_path = resource_path("wm.png")
            inject_watermark(driver, watermark_path)
            time.sleep(1)

            # Prepare file path and save PDF
            file_name = f"{doc_number:02}.pdf"
            file_path = os.path.join(self.save_folder, file_name)
            save_as_pdf(driver, file_path)
            print(f"✅ Document {doc_number} saved successfully to {file_path}")

        except FileNotFoundError as fnf_error:
            print(f"❌ File not found: {fnf_error}")
        except Exception as e:
            print(f"❌ Error occurred: {e}")
        finally:
            if 'driver' in locals():
                driver.quit()


