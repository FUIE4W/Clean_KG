from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from blogs.api import serializers
from blogs.models import PostModel


class PostVieSet(mixins.RetrieveModelMixin, mixins.ListModelMixin, GenericViewSet):
    queryset = PostModel.objects.all().order_by("-created")
    serializer_class = serializers.PostSerializer
    lookup_field = "slug"
