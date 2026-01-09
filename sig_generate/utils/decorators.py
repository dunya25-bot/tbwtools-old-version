import time
import os

def log_time(func):
    """
    A decorator that logs the execution time of a method and includes its name.
    """
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        # Access the function's name using func.__name__
        module_name = func.__module__
        method_name = func.__name__
        

        if not os.getenv('ENV') == 'prod':
            print(f"Method:\t  '{method_name}' took :\t{end_time - start_time:.2f} seconds")
        
        return result
    return wrapper