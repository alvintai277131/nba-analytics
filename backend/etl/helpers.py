import logging
import time
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)


def get_logger(name: str):
    return logging.getLogger(name)


@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=2, min=2, max=30),
    retry=retry_if_exception_type(Exception),
    reraise=True,
)
def fetch_with_retry(fn, *args, **kwargs):
    """Wrap any nba_api call with retry/backoff for rate limiting."""
    try:
        result = fn(*args, **kwargs)
        time.sleep(0.6)  # polite delay
        return result
    except Exception as e:
        logging.warning(f"Request failed, retrying... ({e})")
        raise
