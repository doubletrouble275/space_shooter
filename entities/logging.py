"""Reusable logging behaviour for domain objects."""
import logging


class LoggingMixin:
    @property
    def logger(self):
        return logging.getLogger(f"{self.__class__.__module__}.{self.__class__.__name__}")

    def log_debug(self, message, *args):
        self.logger.debug(message, *args)

    def log_info(self, message, *args):
        self.logger.info(message, *args)
