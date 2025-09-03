from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils.decorators import method_decorator
from django.views import View
from django.core.mail import send_mail
from django.conf import settings
import json
import uuid
import logging

from .models import (
    User, Organization, Role, UserOrganization, 
    Invitation, AuditLog, SSOConfiguration
)
from .decorators import org_admin_required, org_user_required

logger = logging.getLogger(__name__)

class LoginView(View):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def post(self, request):
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            
            # Log the login event
            AuditLog.objects.create(
                user=user,
                org=getattr(request, 'org', None),
                action='user_login',
                resource_type='user',
                resource_id=str(user.id),
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            return JsonResponse({
                'success': True, 
                'message': 'Login successful',
                'user': {
                    'id': str(user.id),
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name
                }
            })
        else:
            return JsonResponse({
                'success': False, 
                'message': 'Invalid credentials'
            }, status=401)

@require_http_methods(["POST"])
@login_required
def logout_view(request):
    # Log the logout event
    AuditLog.objects.create(
        user=request.user,
        org=getattr(request, 'org', None),
        action='user_logout',
        resource_type='user',
        resource_id=str(request.user.id),
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', '')
    )
    
    logout(request)
    return JsonResponse({'success': True, 'message': 'Logout successful'})

@require_http_methods(["POST"])
@org_admin_required
def invite_user(request):
    data = json.loads(request.body)
    email = data.get('email')
    role_id = data.get('role_id')
    
    org = request.org
    
    try:
        role = Role.objects.get(id=role_id, org=org)
    except Role.DoesNotExist:
        return JsonResponse({
            'success': False, 
            'message': 'Role not found'
        }, status=404)
    
    # Check if user already exists in this org
    existing_user = User.objects.filter(email=email).first()
    if existing_user:
        user_org = UserOrganization.objects.filter(user=existing_user, org=org).first()
        if user_org:
            return JsonResponse({
                'success': False, 
                'message': 'User already exists in this organization'
            }, status=400)
    
    # Create invitation
    token = str(uuid.uuid4())
    invitation = Invitation.objects.create(
        email=email,
        token=token,
        org=org,
        role=role,
        invited_by=request.user,
        expires_at=timezone.now() + timezone.timedelta(days=7)
    )
    
    # Send invitation email
    invitation_url = f"https://{org.domain}.{settings.BASE_DOMAIN}/accept-invitation/{token}/"
    
    try:
        send_mail(
            f"Invitation to join {org.name}",
            f"You have been invited to join {org.name}. Click here to accept: {invitation_url}",
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )
    except Exception as e:
        logger.error(f"Failed to send invitation email: {e}")
        return JsonResponse({
            'success': False, 
            'message': 'Failed to send invitation email'
        }, status=500)
    
    # Log the invitation
    AuditLog.objects.create(
        user=request.user,
        org=org,
        action='user_invited',
        resource_type='invitation',
        resource_id=str(invitation.id),
        new_values={'email': email, 'role': role.name}
    )
    
    return JsonResponse({
        'success': True, 
        'message': 'Invitation sent successfully'
    })

@require_http_methods(["GET", "POST"])
def accept_invitation(request, token):
    if request.method == 'GET':
        # Show invitation details
        try:
            invitation = Invitation.objects.get(token=token)
            
            if invitation.is_expired():
                return render(request, 'invitation_expired.html')
            
            if invitation.status != 'pending':
                return render(request, 'invitation_invalid.html')
            
            return render(request, 'accept_invitation.html', {
                'invitation': invitation
            })
            
        except Invitation.DoesNotExist:
            return render(request, 'invitation_invalid.html')
    
    elif request.method == 'POST':
        # Process invitation acceptance
        try:
            invitation = Invitation.objects.get(token=token)
            
            if invitation.is_expired() or invitation.status != 'pending':
                return JsonResponse({
                    'success': False, 
                    'message': 'Invitation is no longer valid'
                }, status=400)
            
            data = json.loads(request.body)
            first_name = data.get('first_name')
            last_name = data.get('last_name')
            password = data.get('password')
            
            # Check if user already exists
            user, created = User.objects.get_or_create(
                email=invitation.email,
                defaults={
                    'username': invitation.email,
                    'first_name': first_name,
                    'last_name': last_name
                }
            )
            
            if created:
                user.set_password(password)
                user.save()
            else:
                # User exists, just add to organization
                pass
            
            # Add user to organization
            UserOrganization.objects.create(
                user=user,
                org=invitation.org,
                role=invitation.role
            )
            
            # Update invitation status
            invitation.status = 'accepted'
            invitation.save()
            
            # Log the acceptance
            AuditLog.objects.create(
                user=user,
                org=invitation.org,
                action='invitation_accepted',
                resource_type='invitation',
                resource_id=str(invitation.id)
            )
            
            return JsonResponse({
                'success': True, 
                'message': 'Invitation accepted successfully'
            })
            
        except Invitation.DoesNotExist:
            return JsonResponse({
                'success': False, 
                'message': 'Invalid invitation'
            }, status=404)

@require_http_methods(["GET"])
@org_user_required
def list_users(request):
    org = request.org
    users = User.objects.filter(
        userorganization__org=org
    ).select_related('userorganization__role')
    
    user_list = []
    for user in users:
        user_org = UserOrganization.objects.get(user=user, org=org)
        user_list.append({
            'id': str(user.id),
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'role': user_org.role.name if user_org.role else None,
            'is_active': user.is_active
        })
    
    return JsonResponse({'users': user_list})

@require_http_methods(["PUT", "DELETE"])
@org_admin_required
def manage_user(request, user_id):
    org = request.org
    
    try:
        user_org = UserOrganization.objects.get(
            user__id=user_id, 
            org=org
        )
    except UserOrganization.DoesNotExist:
        return JsonResponse({
            'success': False, 
            'message': 'User not found in organization'
        }, status=404)
    
    if request.method == 'PUT':
        data = json.loads(request.body)
        
        # Update user role if provided
        if 'role_id' in data:
            try:
                new_role = Role.objects.get(id=data['role_id'], org=org)
                old_role = user_org.role.name if user_org.role else None
                user_org.role = new_role
                user_org.save()
                
                # Log the role change
                AuditLog.objects.create(
                    user=request.user,
                    org=org,
                    action='user_role_changed',
                    resource_type='user',
                    resource_id=user_id,
                    previous_values={'role': old_role},
                    new_values={'role': new_role.name}
                )
                
            except Role.DoesNotExist:
                return JsonResponse({
                    'success': False, 
                    'message': 'Role not found'
                }, status=404)
        
        return JsonResponse({
            'success': True, 
            'message': 'User updated successfully'
        })
    
    elif request.method == 'DELETE':
        # Remove user from organization
        user_id_str = str(user_org.user.id)
        user_org.delete()
        
        # Log the removal
        AuditLog.objects.create(
            user=request.user,
            org=org,
            action='user_removed_from_org',
            resource_type='user',
            resource_id=user_id_str
        )
        
        return JsonResponse({
            'success': True, 
            'message': 'User removed from organization'
        })

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip