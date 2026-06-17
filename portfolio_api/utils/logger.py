import logging


def get_logger(name: str = 'portfolio') -> logging.Logger:
    """Return a configured logger for the given name.

    Usage:
        from portfolio_api.utils.logger import get_logger
        logger = get_logger(__name__)
        logger.info('message')
    """
    return logging.getLogger(name)
