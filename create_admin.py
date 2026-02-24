from django.contrib.auth import get_user_model

User = get_user_model()

if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('Суперпользователь "admin" создан с паролем "admin123"')
else:
    print('Суперпользователь "admin" уже существует')
