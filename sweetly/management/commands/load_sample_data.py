from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from sweetly.models import Category, Product

User = get_user_model()

class Command(BaseCommand):
    help = 'Завантажити тестові дані'

    def handle(self, *args, **options):
        Category.objects.all().delete()
        Product.objects.all().delete()

        categories_data = [
            {'name': 'Торти', 'slug': 'torti'},
            {'name': 'Печиво', 'slug': 'pechievo'},
            {'name': 'Цукерки', 'slug': 'tsukerly'},
            {'name': 'Тістечка', 'slug': 'tistechka'},
        ]

        for cat in categories_data:
            Category.objects.create(**cat)

        products_data = [
            {
                'name': 'Шоколадний торт',
                'slug': 'shokoladnyy-tort',
                'category_name': 'Торти',
                'description': 'Смачний шоколадний торт з карамельною начинкою',
                'price': '450.00',
                'quantity': 10,
            },
            {
                'name': 'Пісочне печиво',
                'slug': 'pisochne-pechyvo',
                'category_name': 'Печиво',
                'description': 'Хрустке пісочне печиво з ваніллю',
                'price': '120.00',
                'quantity': 50,
            },
            {
                'name': 'Цукерки карамельні',
                'slug': 'tsukerly-karameelni',
                'category_name': 'Цукерки',
                'description': 'М\'які цукерки з карамелі та молочного шоколаду',
                'price': '85.00',
                'quantity': 100,
            },
            {
                'name': 'Еклери',
                'slug': 'eklery',
                'category_name': 'Тістечка',
                'description': 'Класичні еклери з кремом і шоколадною глазур\'ю',
                'price': '95.00',
                'quantity': 30,
            },
        ]

        for prod in products_data:
            category = Category.objects.get(name=prod.pop('category_name'))
            Product.objects.create(category=category, **prod)

        self.stdout.write(self.style.SUCCESS('Тестові дані завантажені успішно!'))
