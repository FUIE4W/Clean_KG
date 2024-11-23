from rest_framework.test import APITestCase
from django.urls import reverse
from rest_framework import status

from directories.models import CategoryModel


class CategoryViewSetTest(APITestCase):
    def setUp(self):
        cat = CategoryModel.objects.create(name_ru="Категория 1", parent=None)
        CategoryModel.objects.create(name_ru="Категория 2", parent=None)
        CategoryModel.objects.create(name_ru="Дочерняя", parent_id=cat.id)

        self.url = reverse('v1:directories:categories-list')

    def test_list(self):
        response = self.client.get(self.url)
        response_data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response_data, {
            'count': 2,
            'next': None,
            'previous': None,
            'results': [
                {
                    'id': 1,
                    'name_ru': 'Категория 1',
                    'name_ky': None,
                    'name_en': None,
                    'icon': None,
                    'children': [
                        {
                            'id': 3,
                            'name_ru': 'Дочерняя',
                            'name_ky': None,
                            'name_en': None,
                            'icon': None,
                            'children': [],
                            'additionally': False
                        }
                    ],
                    'additionally': False
                },
                {
                    'id': 2,
                    'name_ru': 'Категория 2',
                    'name_ky': None,
                    'name_en': None,
                    'icon': None,
                    'children': [],
                    'additionally': False
                }
            ]
        })