import asyncio
import types

from adrf.views import APIView


def api_view(http_method_names=None):
    """
    Decorator that converts a function-based view into an APIView subclass.
    Takes a list of allowed methods for the view as an argument.
    """
    http_method_names = ["GET"] if (http_method_names is None) else http_method_names

    def decorator(func):
        def wrapper(request, *args, **kwargs):
            return func(request, *args, **kwargs)
        wrapper.http_method_names = [method.lower() for method in http_method_names]
        wrapper.__name__ = func.__name__
        wrapper.__doc__ = func.__doc__
        wrapper.__module__ = func.__module__
        return wrapper

    return decorator
