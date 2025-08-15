from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from .models import Organization, User, Project, Task, AuditLog

@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('id','name','created_at')

@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ('username','email','organization','role','is_staff')

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('id','name','organization','created_by','created_at')

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('id','title','project','organization','assigned_to','status','due_date')

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('id','task','actor','action','timestamp')
