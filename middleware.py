from django.http import Http404
from django.utils.deprecation import MiddlewareMixin
from .models import Organization
import re

class OrgTenantMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Skip for superadmin routes
        if request.path.startswith('/superadmin/'):
            request.org = None
            return
        
        # Extract domain from hostname
        host = request.get_host()
        domain = host.split(':')[0]  # Remove port if present
        
        # Check if it's a subdomain of our main domain
        base_domain = get_base_domain()  # Implement this based on your deployment
        
        if domain.endswith('.' + base_domain):
            subdomain = domain.replace('.' + base_domain, '')
            try:
                org = Organization.objects.get(domain=subdomain, is_active=True)
                request.org = org
            except Organization.DoesNotExist:
                raise Http404("Organization not found")
        else:
            # Try to find organization by full domain
            try:
                org = Organization.objects.get(domain=domain, is_active=True)
                request.org = org
            except Organization.DoesNotExist:
                raise Http404("Organization not found")

def get_base_domain():
    # This should be configured in your settings
    from django.conf import settings
    return settings.BASE_DOMAIN