from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.db.models import Q
from .models import UserOrganization, Organization

class MultiAuthBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        
        # Get organization from request
        org = getattr(request, 'org', None)
        
        if not org:
            # Super admin login attempt
            try:
                user = UserModel.objects.get(
                    Q(username=username) | Q(email=username),
                    is_superuser=True
                )
                if user.check_password(password):
                    return user
            except UserModel.DoesNotExist:
                return None
        else:
            # Org-level login
            try:
                user = UserModel.objects.get(
                    Q(username=username) | Q(email=username),
                    is_active=True
                )
                
                # Check if user belongs to this organization
                user_org = UserOrganization.objects.filter(
                    user=user, 
                    org=org, 
                    org__is_active=True
                ).first()
                
                if user_org and user.check_password(password):
                    return user
                    
            except UserModel.DoesNotExist:
                return None
        
        return None