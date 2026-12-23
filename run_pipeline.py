import logging

from src.extract.weather import main as extract
from src.transform.weather import main as transform
from src.load.weather import main as load

logger = logging.getLogger(__name__)

def main():
    logger.info("Urban Data Pipeline started.")

    try:
        extract()
        transform()
        load()

    except Exception:
        logger.exception("Urban Data Pipeline failed.")
        raise

    logger.info("Urban Data Pipeline completed successfully.")

if __name__ == "__main__":
    main()

    