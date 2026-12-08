import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import logging

#this logger inherit the root logger's configuration, which we configured in main.py.
logger = logging.getLogger("my_app.FetchWiki")

def create_driver():

    logger.info("Initializing Chrome WebDriver")
    try:
        options = Options()

        # Run Chrome in normal browser mode
        options.add_argument("--headless=new")

        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        )

        options.add_argument("--start-maximized")

        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options
        )
        logger.info("Chrome WebDriver initialized successfully")

        return driver
    
    except:
        #automatically records the exception traceback
        logging.exception("Failed to initialize Chrome WebDriver")
        raise


def scrape_url(url):


    driver = create_driver()

    try:
        # Open URL
        logger.info(f"Opening URL: {url}")
        driver.get(url)

        # Wait until page body is loaded
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        # Allow JavaScript content to render
        time.sleep(random.uniform(3, 6))

        # Extract HTML
        html = driver.page_source
        logger.info("HTML source extracted successfully")

        # Parse HTML
        soup = BeautifulSoup(html, "html.parser")

        # Remove unnecessary elements
        for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
            tag.decompose()

        # Extract paragraphs
        paragraphs = soup.find_all("p")

        content = "\n\n".join(
            p.get_text(" ", strip=True)
            for p in paragraphs
            if p.get_text(strip=True)
        )
        logger.info(
            f"Scraping completed successfully. Extracted {len(content)} characters."
        )

        return content

    except Exception as e:
        logger.exception(f"Scraping failed for URL: {url}")
        return None

    finally:
        driver.quit()
        logger.info("Chrome WebDriver closed")

def fetch_wikipedia_article(url, path = "knowledge_base/scraped_content.txt"):
    # load
    content = scrape_url(url)

    # save in text file
    if content:
        logger.info("saving the content in text file")
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)

            logger.info(f"content saved successfully at {path}")
        except:
            logger.exception(f"failed to save content in text file")
            raise