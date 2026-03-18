import asyncio

from asgiref.sync import async_to_sync
from rest_framework import exceptions
from rest_framework.request import Request, wrap_attributeerrors


import asyncio

from asgiref.sync import async_to_sync
from rest_framework import exceptions
from rest_framework.request import Request, wrap_attributeerrors


class AsyncRequest(Request):

    def __init__(self, request, parsers=None, authenticators=None, negotiator=None, parser_context=None):
        super().__init__(request, parsers, authenticators, negotiator, parser_context)
        self._user = None
        self._authenticator = None

    @property
    def user(self):
        """
        Returns the user associated with the current request, as authenticated
        by the authentication classes provided to the request.
        """
        if not hasattr(self, '_user'):
            self._user = None
        
        if self._user is None:
            self._authenticate()
        
        return self._user

    @user.setter
    def user(self, value):
        """
        Sets the user on the current request. This is necessary to maintain
        compatibility with django.contrib.auth where the user property is
        set in the login and logout functions.

        Note that we also set the user on Django's underlying `HttpRequest`
        instance, ensuring that it is available to any middleware in the stack.
        """
        self._user = value
        # Also set on the underlying HttpRequest instance for middleware compatibility
        self._request.user = value

    def _authenticate(self):
        """
        Authenticates the user using the available authenticators.

        Raises:
            exceptions.APIException: If an exception occurs during authentication.

        """
        if self._authenticator is not None:
            return self._authenticator
        
        for authenticator in self.authenticators:
            try:
                if asyncio.iscoroutinefunction(authenticator.authenticate):
                    user_auth_tuple = async_to_sync(authenticator.authenticate)(self)
                else:
                    user_auth_tuple = authenticator.authenticate(self)
            except exceptions.APIException:
                self._user = None
                self._authenticator = None
                raise
            
            if user_auth_tuple is not None:
                self._user, self._authenticator = user_auth_tuple
                return
        
        self._authenticator = None
