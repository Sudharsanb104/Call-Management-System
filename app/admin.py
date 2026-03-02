from django.contrib import admin

from .models import Profile, TaskLead


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "team")
    list_filter = ("role", "team")
    search_fields = ("user__username", "user__email")


@admin.register(TaskLead)
class TaskLeadAdmin(admin.ModelAdmin):
    list_display = ("name", "mobile_no", "assigned_to", "status", "updated_at")
    list_filter = ("status", "assigned_to")
    search_fields = ("name", "mobile_no", "assigned_to__username")
