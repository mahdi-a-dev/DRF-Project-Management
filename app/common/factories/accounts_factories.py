from django.contrib.auth import get_user_model

User = get_user_model()

def create_test_user(**kwargs):
    defaults = {
        "username": "test_user",
        "password": "test-password",
    }
    defaults.update(kwargs)
    
    return User.objects.create_user(**defaults)