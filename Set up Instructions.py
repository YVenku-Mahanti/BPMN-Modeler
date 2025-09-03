INSTALLED_APPS = [
    # ...
    'user_management',
]

AUTH_USER_MODEL = 'user_management.User'
AUTHENTICATION_BACKENDS = ['user_management.backends.MultiAuthBackend']

MIDDLEWARE = [
    # ...
    'user_management.middleware.OrgTenantMiddleware',
]

BASE_DOMAIN = 'yourdomain.com'  # Your base domain for multi-tenant setup