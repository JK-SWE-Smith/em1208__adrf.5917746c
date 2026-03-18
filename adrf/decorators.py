import asyncio
import types

from adrf.views import APIView


def api_view(http_method_names=None):
    """
    Decorator that converts a function-based view into an APIView subclass.
    Takes a list of allowed methods for the view as an argument.
    """
    if http_method_names is None:
        http_method_names = ['get']
    
    http_method_names = [method.lower() for method in http_method_names]
    
    def decorator(func):
        # Create a new class that extends APIView
        cls = type('View', (APIView,), {
            'http_method_names': http_method_names,
        })
        
        # Assign the function to each allowed HTTP method
        for method in http_method_names:
            setattr(cls, method, func)
        
        return cls
    
    return decorator
