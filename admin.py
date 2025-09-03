from django.contrib import admin
from .models import Organization, User, Role, UserOrganization, Invitation, AuditLog, SSOConfiguration

@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('name', 'domain', 'parent', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'domain')

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_active', 'auth_method')
    list_filter = ('is_active', 'auth_method')
    search_fields = ('username', 'email', 'first_name', 'last_name')

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('name', 'org', 'is_system_role')
    list_filter = ('is_system_role', 'org')
    search_fields = ('name',)

@admin.register(UserOrganization)
class UserOrganizationAdmin(admin.ModelAdmin):
    list_display = ('user', 'org', 'role', 'is_default')
    list_filter = ('org', 'role')
    search_fields = ('user__username', 'user__email', 'org__name')

@admin.register(Invitation)
class InvitationAdmin(admin.ModelAdmin):
    list_display = ('email', 'org', 'status', 'expires_at')
    list_filter = ('status', 'org')
    search_fields = ('email', 'org__name')

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'org', 'action', 'resource_type', 'timestamp')
    list_filter = ('action', 'resource_type', 'org')
    search_fields = ('user__username', 'user__email', 'org__name')
    readonly_fields = ('timestamp',)

@admin.register(SSOConfiguration)
class SSOConfigurationAdmin(admin.ModelAdmin):
    list_display = ('org', 'provider', 'is_active')
    list_filter = ('provider', 'is_active')
    search_fields = ('org__name',)