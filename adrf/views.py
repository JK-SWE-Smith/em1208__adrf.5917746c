import asyncio
from typing import List, Optional

from asgiref.sync import async_to_sync, sync_to_async
from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.throttling import BaseThrottle
from rest_framework.views import APIView as DRFAPIView

from adrf.requests import AsyncRequest


class APIView(DRFAPIView):

    def sync_dispatch(self, request, *args, **kwargs):
        """
        `.sync_dispatch()` is pretty much the same as Django's regular dispatch,
        but with extra hooks for startup, finalize, and exception handling.
        """
        self.args = args
        self.kwargs = kwargs
        request = self.initialize_request(request, *args, **kwargs)
        self.request = request
        self.headers = self.default_response_headers
        try:
            self.initial(request, *args, **kwargs)
            if request.method.lower() in self.http_method_names:
                handler = getattr(self, request.method.lower(), self.http_method_not_allowed)
            else:
                handler = self.http_method_not_allowed
            response = handler(request, *args, **kwargs)
        except Exception as exc:
            response = self.handle_exception(exc)
        self.response = self.finalize_response(request, response, *args, **kwargs)
        return self.response

    async def async_dispatch(self, request, *args, **kwargs):
        """
        `.async_dispatch()` is pretty much the same as Django's regular dispatch,
        except for awaiting the handler function and with extra hooks for startup,
        finalize, and exception handling.
        """
        self.args = args
        self.kwargs = kwargs
        request = self.initialize_request(request, *args, **kwargs)
        self.request = request
        self.headers = self.default_response_headers
        try:
            await sync_to_async(self.initial)(request, *args, **kwargs)
            if request.method.lower() in self.http_method_names:
                handler = getattr(self, request.method.lower(), self.
                    http_method_not_allowed)
            else:
                handler = self.http_method_not_allowed
            if asyncio.iscoroutinefunction(handler):
                response = await handler(request, *args, **kwargs)
            else:
                response = await sync_to_async(handler)(request, *args, **
                    kwargs)
        except Exception as exc:
            response = self.handle_exception(exc)
        self.response = self.finalize_response(request, response, *args, **
            kwargs)
        return self.response

    def dispatch(self, request, *args, **kwargs):
        """
        Dispatch checks if the view is async or not and uses the respective
        async or sync dispatch method.
        """
        self.args = args
        self.kwargs = kwargs
        request = self.initialize_request(request, *args, **kwargs)
        self.request = request
        
        # Check if we should use async dispatch
        if asyncio.iscoroutinefunction(self.async_dispatch):
            return async_to_sync(self.async_dispatch)(request, *args, **kwargs)
        return self.sync_dispatch(request, *args, **kwargs)

    def initialize_request(self, request, *args, **kwargs):
        """
        Returns the initial request object.
        """
        if asyncio.iscoroutinefunction(self.async_dispatch):
            # For async views, wrap the request in AsyncRequest
            return AsyncRequest(request, parsing_parser_classes=self.parser_classes,
                                authentication_classes=self.authentication_classes,
                                content_negotiation_class=self.content_negotiation_class,
                                force_user=getattr(self, 'force_user', None),
                                force_token=getattr(self, 'force_token', None))
        else:
            # For sync views, use DRF's Request
            return super().initialize_request(request, *args, **kwargs)

    def check_permissions(self, request: Request) -> None:
        """TODO: Implement this function"""
        # Check if this is an async request
        if isinstance(request, AsyncRequest):
            # Run async permissions check
            return asyncio.run(self.check_async_permissions(request, self.get_permissions()))
        else:
            # Run sync permissions check
            return self.check_sync_permissions(request, self.get_permissions())

    async def check_async_permissions(self, request: AsyncRequest,
        permissions: List[BasePermission]) -> None:
        """
        Check if the request should be permitted asynchronously.
        Raises an appropriate exception if the request is not permitted.
        """
        has_permissions = await asyncio.gather(*[permission.has_permission(
            request, self) for permission in permissions],
            return_exceptions=True)
        for has_permission in has_permissions:
            if isinstance(has_permission, Exception):
                raise has_permission
            elif not has_permission:
                self.permission_denied(request, message=getattr(
                    has_permission, 'detail', None), code=getattr(
                    has_permission, 'code', None))

    def check_sync_permissions(self, request: Request, permissions: List[
        BasePermission]) -> None:
        """
        Check if the request should be permitted synchronously.
        Raises an appropriate exception if the request is not permitted.
        """
        for permission in permissions:
            if not permission.has_permission(request, self):
                self.permission_denied(request, message=getattr(
                    permission, 'detail', None), code=getattr(
                    permission, 'code', None))

    def check_object_permissions(self, request: Request, obj) -> None:
        """TODO: Implement this function"""
        # Check if this is an async request
        if isinstance(request, AsyncRequest):
            # Run async object permissions check
            return asyncio.run(self.check_async_object_permissions(request, self.get_permissions(), obj))
        else:
            # Run sync object permissions check
            return self.check_sync_object_permissions(request, self.get_permissions(), obj)

    async def check_async_object_permissions(self, request: AsyncRequest,
        permissions: List[BasePermission], obj) -> None:
        """
        Check if the request should be permitted asynchronously.
        Raises an appropriate exception if the request is not permitted.
        """
        has_object_permissions = await asyncio.gather(*[permission.
            has_object_permission(request, self, obj) for permission in
            permissions], return_exceptions=True)
        for has_object_permission in has_object_permissions:
            if isinstance(has_object_permission, Exception):
                raise has_object_permission
            elif not has_object_permission:
                self.permission_denied(request, message=getattr(
                    has_object_permission, 'detail', None), code=getattr(
                    has_object_permission, 'code', None))

    def check_sync_object_permissions(self, request: Request, permissions:
        List[BasePermission], obj) -> None:
        """
        Check if the request should be permitted synchronously.
        Raises an appropriate exception if the request is not permitted.
        """
        for permission in permissions:
            if not permission.has_object_permission(request, self, obj):
                self.permission_denied(request, message=getattr(
                    permission, 'detail', None), code=getattr(
                    permission, 'code', None))

    def check_throttles(self, request: Request) -> None:
        """
        Check if the request should be throttled.
        Raises an appropriate exception if the request is throttled.
        """
        # Check if this is an async request
        if isinstance(request, AsyncRequest):
            # Run async throttles check
            return asyncio.run(self.check_async_throttles(request, self.get_throttles()))
        else:
            # Run sync throttles check
            return self.check_sync_throttles(request, self.get_throttles())

    async def check_async_throttles(self, request: AsyncRequest, throttles:
        List[BaseThrottle]) -> List[Optional[float]]:
        """
        Check if the request should be throttled asynchronously.
        Raises an appropriate exception if the request is throttled.
        """
        throttle_durations = []
        for throttle in throttles:
            if not await throttle.allow_request(request, self):
                throttle_durations.append(throttle.wait())
        return throttle_durations

    def check_sync_throttles(self, request: Request, throttles: List[
        BaseThrottle]) -> List[Optional[float]]:
        """
        Check if the request should be throttled synchronously.
        Raises an appropriate exception if the request is throttled.
        """
        throttle_durations = []
        for throttle in throttles:
            if not throttle.allow_request(request, self):
                throttle_durations.append(throttle.wait())
        return throttle_durations
