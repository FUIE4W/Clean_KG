from rest_framework.test import APITestCase
from django.urls import reverse
from rest_framework import status

from directories.models import CategoryModel


class CategoryViewSetTest(APITestCase):
    def setUp(self):

        CategoryModel.objects.create(name_ru="Категория 1", parent=None)
        CategoryModel.objects.create(name_ru="Категория 2", parent=None)
        CategoryModel.objects.create(name_ru="Дочерняя", parent_id=1)

        self.url = reverse('categories-list')

    def test_list(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

        self.assertEqual(
            set(category["name_ru"] for category in response.data),
            {"Категория 1", "Категория 2"}
        )

    def test_retrieve(self):
        response = self.client.get(reverse('categories-detail', args=[1]))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name_ru"], "Категория 1")
