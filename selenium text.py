# import os
# import time
# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.chrome.options import Options
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC

# # Path to chromedriver.exe
# CHROMEDRIVER_PATH = os.path.join(os.getcwd(), "chromedriver.exe")

# # Use your **actual Chrome profile path** where WhatsApp is logged in
# PROFILE_PATH = r"C:\Users\T460\AppData\Local\Google\Chrome\User Data\Default"

# chrome_options = Options()
# chrome_options.add_argument(f"--user-data-dir={PROFILE_PATH}")
# chrome_options.add_argument("--start-maximized")
# chrome_options.add_experimental_option("excludeSwitches", ["enable-logging"])

# # Start Chrome
# service = Service(CHROMEDRIVER_PATH)
# driver = webdriver.Chrome(service=service, options=chrome_options)

# # Open WhatsApp Web
# driver.get("https://web.whatsapp.com/")
# print("📱 WhatsApp Web opened...")

# wait = WebDriverWait(driver, 60)
# wait.until(EC.presence_of_element_located((By.XPATH, "//div[@role='textbox']")))
# print("✅ Logged in!")

# # Track messages already read
# read_messages = set()

# try:
#     while True:
#         # Get all incoming messages
#         incoming_elements = driver.find_elements(
#             By.XPATH,
#             "//div[contains(@class,'message-in')]//span[@dir='ltr']"
#         )

#         for msg in incoming_elements:
#             text = msg.text.strip()
#             if text and text not in read_messages:
#                 read_messages.add(text)
#                 driver.execute_script("arguments[0].scrollIntoView(true);", msg)
#                 print("📩 New message:", text)

#         time.sleep(2)

# except KeyboardInterrupt:
#     print("🛑 Exiting...")

# finally:
#     driver.quit()

# whatsapp_selenium_monitor_final.py
# Real-time WhatsApp monitor using Selenium (fixed profile & automatic new message detection)

import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ---------- PATH SETUP ----------
CHROMEDRIVER_PATH = os.path.join(os.getcwd(), "chromedriver.exe")

# Use a dedicated temporary Chrome profile to avoid crashes
TEMP_PROFILE_PATH = os.path.join(os.getcwd(), "whatsapp_temp_profile")
os.makedirs(TEMP_PROFILE_PATH, exist_ok=True)

# ---------- CHROME OPTIONS ----------
chrome_options = Options()
chrome_options.add_argument(f"--user-data-dir={TEMP_PROFILE_PATH}")
chrome_options.add_argument("--start-maximized")
chrome_options.add_argument("--remote-debugging-port=9222")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_experimental_option("excludeSwitches", ["enable-logging"])

# ---------- START CHROME ----------
service = Service(CHROMEDRIVER_PATH)
driver = webdriver.Chrome(service=service, options=chrome_options)

# ---------- OPEN WHATSAPP WEB ----------
driver.get("https://web.whatsapp.com/")
print("📱 WhatsApp Web opened. Scan QR if needed...")

# Wait for chat box to load
wait = WebDriverWait(driver, 120)
try:
    wait.until(EC.presence_of_element_located((By.XPATH, "//div[@role='textbox']")))
    print("✅ Logged in!")
except:
    print("⚠️ WhatsApp login not detected. Scan QR manually.")
    driver.quit()
    raise SystemExit(1)

# ---------- MESSAGE TRACKING ----------
read_messages = set()

try:
    while True:
        # Get all incoming messages
        incoming_elements = driver.find_elements(
            By.XPATH,
            "//div[contains(@class,'message-in')]//span[@dir='ltr']"
        )

        # Loop through messages in order
        for msg in incoming_elements:
            text = msg.text.strip()
            if text and text not in read_messages:
                read_messages.add(text)
                driver.execute_script("arguments[0].scrollIntoView(true);", msg)
                print("📩 New message:", text)

        time.sleep(2)  # Poll every 2 seconds

except KeyboardInterrupt:
    print("🛑 Exiting...")

finally:
    driver.quit()
