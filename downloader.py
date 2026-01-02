#!/bin/env python3
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.core.os_manager import ChromeType
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os

class Downloader:
    def __init__(self):
        self.service = Service(ChromeDriverManager(chrome_type=ChromeType.CHROMIUM).install())
        self.driver = webdriver.Chrome(service=self.service)

    def load(self, url, findClass, waitTime=10):
        self.driver.get(url)

        try:
            wait = WebDriverWait(self.driver, waitTime)

            target_element = wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, findClass))
            )

            return self.driver.page_source

        except Exception as e:
            print(f"E: Load JS: {e}")
            return None

    def __del__(self):
        if hasattr(self, 'driver') and self.driver:
            try:
                self.driver.quit()
            except Exception as e:
                print(f"E: Driver cleanup: {e}")


def DownloadALL():
    curl = Downloader()
    pageIndex = 1
    lastCachedPage = None

    while True:
        resp = curl.load(f"https://deshimula.com/stories/{pageIndex}","break-line")

        print(f"E: Downloaded page {pageIndex}")
        os.makedirs("downloaded_pages", exist_ok=True)

        if lastCachedPage == resp:
            print("Reached last page, exiting...")
            break
        lastCachedPage = resp

        if resp:
            with open(f"downloaded_pages/page_{pageIndex}.html", "w", encoding="utf-8") as writter:
                writter.write(resp)
        else:
            print("Failed to load page")

        pageIndex += 1

if __name__ == "__main__":
    DownloadALL()