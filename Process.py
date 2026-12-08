import re
import logging

#this logger inherit the root logger's configuration, which we configured in main.py.
logger = logging.getLogger("my_app.Process")

def clean_content(path="knowledge_base/scraped_content.txt"):
    logger.info(f"Starting content cleaning for file {path}")

    try:
        # Read file
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()

        logger.info(f"File read successfully | total characters: {len(content)}")

        # Remove square brackets and parentheses content
        original_length = len(content)

        content = re.sub(r'\[.*?\]|\(.*?\)', "", content)

        cleaned_length = len(content)
        removed_chars = original_length - cleaned_length

        logger.info(
            f"Content cleaning completed | total Characters removed: {removed_chars}"
        )

        # Save cleaned content
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)

        logger.info(
            f"Processed content saved successfully at {path}"
        )

    except Exception:
        logger.exception(f"Content cleaning failed for file: {path}")
        raise

