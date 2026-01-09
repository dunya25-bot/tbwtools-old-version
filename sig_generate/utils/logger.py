import logging
import os

class SingletonType(type):
    _instances = {}
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super(SingletonType, cls).__call__(*args, **kwargs)
        return cls._instances[cls]

class BaseLogger(metaclass=SingletonType):
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.propagate = False
        self.logger.handlers.clear()
        self.logger.setLevel(logging.DEBUG)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        self._configure_handlers(formatter)

    def _configure_handlers(self, formatter):
        raise NotImplementedError("Subclasses should implement this method.")

    def get_logger(self):
        return self.logger

class DebugLogger(BaseLogger):
    def _configure_handlers(self, formatter):
        ch = logging.StreamHandler()
        ch.setFormatter(formatter)
        self.logger.addHandler(ch)

class ProductionLogger(BaseLogger):
    def _configure_handlers(self, formatter):
        self.logger.addHandler(logging.NullHandler())


def get_logger(production=False):
    if production:
        return ProductionLogger().get_logger()
    return DebugLogger().get_logger()

# Example usage:
# from sig_generate.utils.logger import get_logger
# logger = get_logger(production=os.getenv('ENV') == 'production')
# logger.info("This is an info message.")
