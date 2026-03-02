from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    ROLE_ADMIN = "admin"
    ROLE_EMPLOYEE = "employee"
    ROLE_MANAGER = "manager"
    ROLE_CHOICES = [
        (ROLE_ADMIN, "Admin"),
        (ROLE_EMPLOYEE, "Employee"),
        (ROLE_MANAGER, "Manager"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_EMPLOYEE)
    team = models.CharField(max_length=100, blank=True, default="")

    def __str__(self):
        if self.team:
            return f"{self.user.username} ({self.role} - {self.team})"
        return f"{self.user.username} ({self.role})"


class TaskLead(models.Model):
    STATUS_PENDING = "pending"
    STATUS_INTERESTED = "interested"
    STATUS_NOT_INTERESTED = "not_interested"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_INTERESTED, "Interested"),
        (STATUS_NOT_INTERESTED, "Not Interested"),
    ]

    name = models.CharField(max_length=255)
    mobile_no = models.CharField(max_length=20)
    assigned_by = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="assigned_leads"
    )
    assigned_to = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="employee_leads"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    notes = models.TextField(blank=True)
    called_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.mobile_no} ({self.status})"


class CallActivity(models.Model):
    task = models.ForeignKey(
        TaskLead, on_delete=models.CASCADE, related_name="call_activities"
    )
    employee = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="call_activities"
    )
    status = models.CharField(max_length=20, choices=TaskLead.STATUS_CHOICES)
    notes = models.TextField(blank=True)
    called_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee.username} - {self.task.name} ({self.status})"
