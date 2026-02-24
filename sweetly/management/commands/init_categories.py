from django.core.management.base import BaseCommand
from sweetly.models import Category

class Command(BaseCommand):
    help = 'Інініціалізація категорій'

    def handle(self, *args, **options):
        categories = [
            {'name': 'Торти', 'slug': 'torti'},
            {'name': 'Печиво', 'slug': 'pechievo'},
            {'name': 'Цукерки', 'slug': 'tsukerly'},
            {'name': 'Тістечка', 'slug': 'tistechka'},
        ]

        for cat in categories:
            category, created = Category.objects.get_or_create(
                slug=cat['slug'],
                defaults={'name': cat['name']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Створено категорію: {category.name}'))
            else:
                self.stdout.write(f'Категорія вже існує: {category.name}')

        self.stdout.write(self.style.SUCCESS('Категорії ініціалізовані успішно!'))
