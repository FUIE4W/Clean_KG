from rest_framework import serializers

from blogs.models import PostModel


class PostSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostModel
        fields = (
            "id",
            "title_ky",
            "title_ru",
            "title_en",
            "slug",
            "image",
            "content_ky",
            "content_ru",
            "content_en",
            "published_date",
        )
