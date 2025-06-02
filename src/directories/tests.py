from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from taggit.models import Tag

from directories.models import CategoryModel, CityModel, KeyModel, KeyValueModel, TypeOfRoomModel


class CategoryViewSetTest(APITestCase):
    def setUp(self):
        cat = CategoryModel.objects.create(name_ru="Категория 1", parent=None)
        CategoryModel.objects.create(name_ru="Категория 2", parent=None)
        CategoryModel.objects.create(name_ru="Дочерняя", parent_id=cat.id)

        self.url = reverse("v1:directories:categories-list")

    def test_list(self):
        response = self.client.get(self.url)
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response_data,
            {
                "count": 2,
                "next": None,
                "previous": None,
                "results": [
                    {
                        "id": 1,
                        "name_ru": "Категория 1",
                        "name_ky": None,
                        "name_en": None,
                        "icon": None,
                        "children": [
                            {
                                "id": 3,
                                "name_ru": "Дочерняя",
                                "name_ky": None,
                                "name_en": None,
                                "icon": None,
                                "children": [],
                                "additionally": False,
                            }
                        ],
                        "additionally": False,
                    },
                    {
                        "id": 2,
                        "name_ru": "Категория 2",
                        "name_ky": None,
                        "name_en": None,
                        "icon": None,
                        "children": [],
                        "additionally": False,
                    },
                ],
            },
        )

    def test_search_name_ru(self):
        response = self.client.get(self.url, {"search": "Категория 1"})
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response_data["count"], 1)
        self.assertEqual(response_data["results"][0]["name_ru"], "Категория 1")

    def test_search_name_ky(self):
        response = self.client.get(self.url, {"search": "Киргизское название"})
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response_data["count"], 0)

    def test_search_name_en(self):

        response = self.client.get(self.url, {"search": "English Name"})
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response_data["count"], 0)


class CityViewSetTest(APITestCase):
    def setUp(self):
        CityModel.objects.create(name="Город 1")
        CityModel.objects.create(name="Город 2")
        self.url = reverse("v1:directories:cities-list")

    def test_list(self):
        response = self.client.get(self.url)
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response_data,
            {
                "count": 2,
                "next": None,
                "previous": None,
                "results": [
                    {
                        "id": 1,
                        "name": "Город 1",
                    },
                    {
                        "id": 2,
                        "name": "Город 2",
                    },
                ],
            },
        )

    def test_cache_behavior(self):
        response_1 = self.client.get(self.url)
        self.assertEqual(response_1.status_code, status.HTTP_200_OK)

        CityModel.objects.create(name="Город 3")

        response_2 = self.client.get(self.url)
        self.assertEqual(response_2.status_code, status.HTTP_200_OK)
        self.assertNotIn("Город 3", [city["name"] for city in response_2.json()["results"]])


class TranslateVieSetTest(APITestCase):
    def setUp(self):
        KeyValueModel.objects.all().delete()

        key1 = KeyModel.objects.create(name="Key 1")
        key2 = KeyModel.objects.create(name="Key 2")

        KeyValueModel.objects.update_or_create(
            key=key1,
            defaults={
                "name_ru": "Значение 1 на русском",
                "name_ky": "Маани 1 кыргызча",
                "name_en": "Value 1 in English",
            },
        )
        KeyValueModel.objects.update_or_create(
            key=key2,
            defaults={
                "name_ru": "Значение 2 на русском",
                "name_ky": "Маани 2 кыргызча",
                "name_en": "Value 2 in English",
            },
        )
        self.url = reverse("v1:directories:translate-list")

    def test_list(self):
        response = self.client.get(self.url)
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response_data,
            {
                "count": 2,
                "next": None,
                "previous": None,
                "results": [
                    {
                        "id": 1,
                        "name": "Key 1",
                        "key_values": {
                            "name_ru": "Значение 1 на русском",
                            "name_ky": "Маани 1 кыргызча",
                            "name_en": "Value 1 in English",
                        },
                    },
                    {
                        "id": 2,
                        "name": "Key 2",
                        "key_values": {
                            "name_ru": "Значение 2 на русском",
                            "name_ky": "Маани 2 кыргызча",
                            "name_en": "Value 2 in English",
                        },
                    },
                ],
            },
        )

    def test_search_name_ru(self):
        response = self.client.get(self.url, {"search": "Значение 1 на русском"})
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response_data["count"], 2)
        self.assertEqual(
            response_data["results"][0]["key_values"]["name_ru"], "Значение 1 на русском"
        )

    def test_search_name_ky(self):
        response = self.client.get(self.url, {"search": "Маани 1 кыргызча"})
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response_data["count"], 2)
        self.assertEqual(response_data["results"][0]["key_values"]["name_ky"], "Маани 1 кыргызча")

    def test_search_name_en(self):
        response = self.client.get(self.url, {"search": "Value 1 in English"})
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response_data["count"], 2)
        self.assertEqual(response_data["results"][0]["key_values"]["name_en"], "Value 1 in English")


class TypeOfRoomViewSetTest(APITestCase):
    def setUp(self):
        TypeOfRoomModel.objects.create(name_ru="Комната 1")
        TypeOfRoomModel.objects.create(name_ru="Комната 2")
        TypeOfRoomModel.objects.create(name_ru="Комната 3")

        self.url = reverse("v1:directories:typs-of-rooms-list")

    def test_list(self):
        response = self.client.get(self.url)
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response_data,
            {
                "count": 3,
                "next": None,
                "previous": None,
                "results": [
                    {
                        "id": 1,
                        "name_ru": "Комната 1",
                        "name_ky": None,
                        "name_en": None,
                    },
                    {
                        "id": 2,
                        "name_ru": "Комната 2",
                        "name_ky": None,
                        "name_en": None,
                    },
                    {
                        "id": 3,
                        "name_ru": "Комната 3",
                        "name_ky": None,
                        "name_en": None,
                    },
                ],
            },
        )

    def test_search(self):
        response = self.client.get(self.url, {"search": "Комната 2"})
        response_data = response.json()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response_data["count"], 1)
        self.assertEqual(response_data["results"][0]["name_ru"], "Комната 2")

    def test_search_name_ru(self):
        response = self.client.get(self.url, {"search": "Комната 1"})
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response_data["count"], 1)
        self.assertEqual(response_data["results"][0]["name_ru"], "Комната 1")

    def test_search_name_ky(self):
        response = self.client.get(self.url, {"search": "Кыргыз аты"})
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response_data["count"], 0)

    def test_search_name_en(self):
        response = self.client.get(self.url, {"search": "English Name"})
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response_data["count"], 0)


class TagViewSetTest(APITestCase):
    def setUp(self):
        Tag.objects.create(name="Тег 1")
        Tag.objects.create(name="Тег 2")
        Tag.objects.create(name="Особенный тег")
        self.url = reverse("v1:directories:tags-list")

    def test_list(self):
        response = self.client.get(self.url)
        response_data = response.json()
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_search(self):
        response = self.client.get(self.url, {"search": "Особенный"})
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response_data["count"], 1)
        self.assertEqual(response_data["results"][0]["name"], "Особенный тег")
