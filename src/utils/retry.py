"""Retry utilities for handling failed requests with exponential backoff."""

import time
from typing import Callable, Any, Optional
from functools import wraps


def retry_with_backoff(
    max_retries: int = 3,
    initial_delay: float = 1.0,
    backoff_factor: float = 2.0,
    exceptions: tuple = (Exception,)
):
    """Decorator for retrying functions with exponential backoff.

    Args:
        max_retries: Maximum number of retry attempts
        initial_delay: Initial delay in seconds before first retry
        backoff_factor: Multiplier for delay after each retry
        exceptions: Tuple of exception types to catch and retry

    Returns:
        Decorated function that retries on failure
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            delay = initial_delay
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e

                    if attempt < max_retries:
                        print(f"  - Retry {attempt + 1}/{max_retries} after {delay:.1f}s...")
                        time.sleep(delay)
                        delay *= backoff_factor
                    else:
                        print(f"  - Failed after {max_retries} retries")

            # If all retries failed, raise the last exception
            raise last_exception

        return wrapper
    return decorator


def execute_with_retry(
    func: Callable,
    max_retries: int = 3,
    initial_delay: float = 1.0,
    backoff_factor: float = 2.0,
    fallback_value: Optional[Any] = None,
    exceptions: tuple = (Exception,)
) -> Any:
    """Execute a function with retry logic and optional fallback.

    Args:
        func: Function to execute
        max_retries: Maximum number of retry attempts
        initial_delay: Initial delay in seconds before first retry
        backoff_factor: Multiplier for delay after each retry
        fallback_value: Value to return if all retries fail (instead of raising)
        exceptions: Tuple of exception types to catch and retry

    Returns:
        Function result or fallback_value if all retries failed
    """
    delay = initial_delay
    last_exception = None

    for attempt in range(max_retries + 1):
        try:
            return func()
        except exceptions as e:
            last_exception = e

            if attempt < max_retries:
                print(f"  - Retry {attempt + 1}/{max_retries} after {delay:.1f}s...")
                time.sleep(delay)
                delay *= backoff_factor
            else:
                print(f"  - Failed after {max_retries} retries")

    # If fallback value is provided, return it instead of raising
    if fallback_value is not None:
        return fallback_value

    # Otherwise raise the last exception
    raise last_exception
