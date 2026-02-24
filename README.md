# Sweetly - Інтернет-магазин солодощів

Повнофункціональний Django проєкт інтернет-магазину солодощів з українським інтерфейсом.

## Можливості

- Каталог товарів з категоріями
- Система користувачів з реєстрацією/логіном
- Кошик на основі сесій
- Оформлення замовлень
- Улюблені товари
- Адміністративна панель
- Пошук з автодовершенням
- Responsive дизайн на Bootstrap 5
- Docker підтримка

## Встановлення

### Локально

```bash
git clone <repo>
cd sweetly
python -m venv venv
source venv/bin/activate  # Linux/Mac
# або
venv\Scripts\activate  # Windows

pip install -r requirements.txt
python manage.py migrate
python manage.py init_categories
python manage.py createsuperuser
python manage.py runserver
```

Сайт буде доступний на http://localhost:8000
Адмін на http://localhost:8000/admin

### Docker

```bash
docker-compose up --build
python manage.py migrate
python manage.py init_categories
python manage.py createsuperuser
```

## Структура

- `config/` - налаштування проєкту
- `sweetly/` - основний app
- `templates/` - HTML шаблони
- `static/` - статичні файли
- `media/` - завантажені файли
- `sweetly/management/commands/` - management commands

## Моделі

- CustomUser - розширена модель користувача
- Category - категорії товарів
- Product - товари
- ProductImage - зображення товарів
- Favorite - улюблені товари
- Order - замовлення
- OrderItem - товари в замовленні

## Функціонал

### Користувач
- Реєстрація/логін/логаут
- Редагування профілю
- Улюблені товари
- Історія замовлень

### Каталог
- Список товарів з пагінацією
- Фільтрація та сортування
- Детальна сторінка товару
- Галерея зображень
- Схожі товари

### Кошик
- Session-based збереження
- Додавання/видалення товарів
- Зміна кількості
- Оформлення замовлення

### Адмін
- Управління товарами з inline зображеннями
- Управління замовленнями
- Фільтрація та пошук

## Deploy

Готово для Railway/Render з Dockerfile та docker-compose.

## Стек

- Django 5.0.3
- SQLite
- Bootstrap 5
- Pillow
- django-filter
- Whitenoise
- Gunicorn
