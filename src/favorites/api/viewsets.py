from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAuthenticated

from app.api.viewsets import ResponseWithRetrieveSerializerMixin
from favorites.api import serializers
from favorites.api.filters import FavoriteFilter
from favorites.models import FavoriteModel


class FavoriteViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    ResponseWithRetrieveSerializerMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsAuthenticated]
    serializer_class = serializers.FavoriteSerializer
    queryset = FavoriteModel.objects.all()
    filterset_class = FavoriteFilter

    def get_queryset(self):
        return FavoriteModel.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
