import time
import logging
from typing import Callable, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


def with_retry(fn: Callable[[], T], max_retries: int = 3) -> T:
    """Execute a function with exponential backoff retry logic.

    Args:
        fn: Callable to execute.
        max_retries: Maximum number of retry attempts.

    Returns:
        The return value of fn on success.

    Raises:
        The last exception encountered after all retries are exhausted.
    """
    retries = 0
    while True:
        try:
            return fn()
        except Exception as e:
            retries += 1
            if retries >= max_retries:
                logger.error(f"Failed after {max_retries} retries: {e}")
                raise
            wait_time = 2 ** retries
            logger.warning(f"Retry {retries}/{max_retries}, waiting {wait_time}s")
            time.sleep(wait_time)
