"""
operations.py
Core arithmetic operations for the FastAPI Calculator.
Each function is intentionally simple and pure (no side effects),
which makes them easy to unit test in isolation.
"""
import logging
logger = logging.getLogger(__name__)
def add(a: float, b: float) -> float:
    """Return the sum of a and b."""
    result = a + b
    logger.info(f"ADD: {a} + {b} = {result}")
    return result
def subtract(a: float, b: float) -> float:
    """Return the difference of a and b."""
    result = a - b
    logger.info(f"SUBTRACT: {a} - {b} = {result}")
    return result
def multiply(a: float, b: float) -> float:
    """Return the product of a and b."""
    result = a * b
    logger.info(f"MULTIPLY: {a} * {b} = {result}")
    return result
def divide(a: float, b: float) -> float:
    """
    Return the quotient of a and b.
    Raises:
        ValueError: if b is 0, since division by zero is undefined.
    """
    if b == 0:
        logger.error(f"DIVIDE ERROR: attempted to divide {a} by zero")
        raise ValueError("Cannot divide by zero")
    result = a / b
    logger.info(f"DIVIDE: {a} / {b} = {result}")
    return result
