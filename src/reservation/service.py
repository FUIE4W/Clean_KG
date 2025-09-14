from django.db import models
from django.utils import timezone
from datetime import date, datetime


class LoginReservationService:
    FIELDS = [
        "state",
        "status",
        "date_time_of_cleaning",
        "regularity",
        "contact_person",
        "address",
        "payment_method",
        "additional_information",
        "first_name",
        "last_name",
        "patronymic",
        "email",
        "phones",
        "type_of_appeal",
        "order_type",
        "type_of_room",
        "additionally",
        "acceptance",
        "agreement",
        "manager",
    ]

    @staticmethod
    def serialize_value(value):
        if value is None:
            return None

        if isinstance(value, (datetime, date)):
            return value.isoformat()

        if isinstance(value, models.Model):
            return getattr(value, "pk", None)

        if hasattr(value, "all") and hasattr(value, "values_list"):
            return list(value.values_list("id", flat=True))

        if isinstance(value, (list, tuple)):
            if all(isinstance(v, models.Model) for v in value):
                return [getattr(v, "pk", None) for v in value]
            return list(value)

        if isinstance(value, dict):
            return dict(value)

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
        changes = {}
        for f in cls.FIELDS:
            old_val = old_values.get(f)
            new_val = new_values.get(f)
            if old_val != new_val:
                changes[f] = {
                    "old": old_val,
                    "new": new_val,
                }

        if not changes:
            return False

        entry = {
            "timestamp": timezone.now().isoformat(),
            "user_id": getattr(user, "id", None) if user else None,
            "changes": changes,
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



class ReservationServiceLogService:
    FIELDS = [
        "service_id",
        "quantity",
        "price",
        "total_price",
        "discount",
    ]

    @staticmethod
    def serialize_value(value):
        if value is None:
            return None

        if isinstance(value, (datetime, date)):
            return value.isoformat()

        if isinstance(value, models.Model):
            return getattr(value, "pk", None)

        if hasattr(value, "all") and hasattr(value, "values_list"):
            return list(value.values_list("id", flat=True))

        if isinstance(value, (list, tuple)):
            if all(isinstance(v, models.Model) for v in value):
                return [getattr(v, "pk", None) for v in value]
            return list(value)

        if isinstance(value, dict):
            return dict(value)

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
            "changes": changes,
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