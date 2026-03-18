import asyncio
import inspect
from functools import update_wrapper

from django.utils.decorators import classonlymethod
from django.utils.functional import classproperty
from rest_framework.viewsets import ViewSetMixin as DRFViewSetMixin

from adrf import mixins
from adrf.generics import GenericAPIView
from adrf.utils import getmembers
from adrf.views import APIView


class ViewSetMixin(DRFViewSetMixin):
    """
    This is the magic.

    Overrides `.as_view()` so that it takes an `actions` keyword that performs
    the binding of HTTP methods to actions on the Resource.

    For example, to create a concrete view binding the 'GET' and 'POST' methods
    to the 'alist' and 'acreate' actions...

    view = MyViewSet.as_view({'get': 'alist', 'post': 'acreate'})
    """


class ViewSet(ViewSetMixin, APIView):
    _ASYNC_NON_DISPATCH_METHODS = [
        "check_async_object_permissions",
        "async_dispatch",
        "check_async_permissions",
        "check_async_throttles",
    ]

    @classproperty
    def view_is_async(cls):
        """
        Checks whether any viewset methods are coroutines.
        """
        return any(
            asyncio.iscoroutinefunction(function)
            for name, function in getmembers(
                cls, inspect.iscoroutinefunction, exclude_names=["view_is_async"]
            )
            if not name.startswith("__") and name not in cls._ASYNC_NON_DISPATCH_METHODS
        )


class GenericViewSet(ViewSet, GenericAPIView):
    _ASYNC_NON_DISPATCH_METHODS = ViewSet._ASYNC_NON_DISPATCH_METHODS + [
        "aget_object",
        "apaginate_queryset",
        "get_apaginated_response",
    ]


class ReadOnlyModelViewSet(
    mixins.RetrieveModelMixin, mixins.ListModelMixin, GenericViewSet
):
    """
    A viewset that provides default asynchronous `list()` and `retrieve()` actions.
    """

    pass


class ModelViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    """
    A viewset that provides default asynchronous `create()`, `retrieve()`, `update()`,
    `partial_update()`, `destroy()` and `list()` actions.
    """

    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if getattr(self, 'swagger_fake_view', False):
            return []

        permission_classes = [IsAuthenticated]
        if self.request.user and self.request.user.is_authenticated or self.request.user.is_staff:
            permission_classes = [IsAdminUser]

        return [permission()() for permission in permission_classes]
