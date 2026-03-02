from django.urls import path

from .views import (
    UserLoginView,
    admin_dashboard,
    employee_dashboard,
    home,
    logout_user,
    manager_dashboard,
    update_task_status,
)

urlpatterns = [
    path("", home, name="home"),
    path("login/", UserLoginView.as_view(), name="login"),
    path("logout/", logout_user, name="logout"),
    path("admin-dashboard/", admin_dashboard, name="admin_dashboard"),
    path("employee-dashboard/", employee_dashboard, name="employee_dashboard"),
    path("employee-dashboard/update/<int:task_id>/", update_task_status, name="update_task_status"),
    path("manager-dashboard/", manager_dashboard, name="manager_dashboard"),
]
