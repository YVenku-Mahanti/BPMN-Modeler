from django.http import JsonResponse
from functools import wraps
from .models import UserOrganization, Role

def org_user_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        org = getattr(request, 'org', None)
        if not org:
            return JsonResponse({
                'success': False, 
                'message': 'Organization context required'
            }, status=400)
        
        # Check if user belongs to this organization
        user_org = UserOrganization.objects.filter(
            user=request.user, 
            org=org
        ).first()
        
        if not user_org:
            return JsonResponse({
                'success': False, 
                'message': 'Access denied: Not a member of this organization'
            }, status=403)
        
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def org_admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        org = getattr(request, 'org', None)
        if not org:
            return JsonResponse({
                'success': False, 
                'message': 'Organization context required'
            }, status=400)
        
        # Check if user is admin in this organization
        user_org = UserOrganization.objects.filter(
            user=request.user, 
            org=org
        ).select_related('role').first()
        
        if not user_org:
            return JsonResponse({
                'success': False, 
                'message': 'Access denied: Not a member of this organization'
            }, status=403)
        
        # Check if user has admin permissions
        if not user_org.role or 'admin' not in user_org.role.permissions:
            return JsonResponse({
                'success': False, 
                'message': 'Access denied: Admin privileges required'
            }, status=403)
        
        return view_func(request, *args, **kwargs)
    return _wrapped_view