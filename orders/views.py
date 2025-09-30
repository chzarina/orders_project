from rest_framework import viewsets, permissions, filters
from .models import Order
from .serializers import OrderSerializer
from .permissions import IsOwnerOrAdmin
from django_filters.rest_framework import DjangoFilterBackend

class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        qs = Order.objects.all().select_related('user').prefetch_related('items__product')
        user = self.request.user
        if not user.is_staff:
            qs = qs.filter(user=user)
        return qs


    def update(self, request, *args, **kwargs):
        # Prevent non-admin users from changing order status
        if 'status' in request.data and not request.user.is_staff:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only admin users can change order status.")
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        if 'status' in request.data and not request.user.is_staff:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only admin users can change order status.")
        return super().partial_update(request, *args, **kwargs)
