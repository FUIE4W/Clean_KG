from django.db import models
from django.utils import timezone
from datetime import date, datetime


class LoginReservationService:
    FIELDS = [
        "state",
        "status",
        "date_time_of_cleaning",
        "regularity",
        "contact_person_id",
        "address_id",
        "payment_method",
        "additional_information",
        "first_name",
        "last_name",
        "patronymic",
        "email",
        "phones",
    ]

    @staticmethod
    def serialize_value(value):
        if value is None:
            return None
        if isinstance(value, models.Model):
            return getattr(value, "pk", None)
        if isinstance(value, (datetime, date)):
            return value.isoformat()
        if isinstance(value, list):
            return value
        if hasattr(value, "all") and hasattr(value, "values_list"):
            try:
                return list(value.values_list("id", flat=True))
            except Exception:
                try:
                    return list(value)
                except Exception:
                    return str(value)
        return value

    @classmethod
    def get_old_values(cls, instance):
        return {f: cls.serialize_value(getattr(instance, f, None)) for f in cls.FIELDS}

    @classmethod
    def get_new_values_from_validated(cls, instance, validated_data):
        result = {}
        for f in cls.FIELDS:
            if f in validated_data:
                val = validated_data[f]
            else:
                val = getattr(instance, f, None)
            result[f] = cls.serialize_value(val)
        return result

    @classmethod
    def log_changes(cls, instance, old_values, new_values, user=None):
        changes = {
            f: {"old": old_values.get(f), "new": new_values.get(f)}
            for f in cls.FIELDS
            if old_values.get(f) != new_values.get(f)
        }
        if not changes:
            return False
        entry = {
            "timestamp": timezone.now().isoformat(),
            "user_id": getattr(user, "id", None) if user else None,
            **changes,
        }
        history = instance.changes or []
        history.append(entry)
        instance.changes = history
        instance.save(update_fields=["changes"])
        return True

    @classmethod
    def perform_update(cls, instance, serializer, user=None):
        old_values = cls.get_old_values(instance)
        updated_instance = serializer.save()
        new_values = cls.get_new_values_from_validated(updated_instance, serializer.validated_data)
        cls.log_changes(updated_instance, old_values, new_values, user=user)
        return updated_instance