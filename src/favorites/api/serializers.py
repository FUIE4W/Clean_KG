from rest_framework import serializers

from favorites.models import FavoriteModel


class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = FavoriteModel
        fields = ["id", "company", "employee"]

    def validate(self, attrs):
        if attrs.get("company") and attrs.get("employee"):
            raise serializers.ValidationError(
                "You can only favorite a company or an employee, not both."
            )
        if not attrs.get("company") and not attrs.get("employee"):
            raise serializers.ValidationError(
                "You must specify either a company or an employee to favorite."
            )
        return attrs
