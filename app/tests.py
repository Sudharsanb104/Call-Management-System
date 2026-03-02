from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import Profile, TaskLead


class AdminTeamAssignmentTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="admin1", password="pass123")
        self.admin.profile.role = Profile.ROLE_ADMIN
        self.admin.profile.save()

        self.team_members = [
            User.objects.create_user(username="emp1", password="pass123"),
            User.objects.create_user(username="emp2", password="pass123"),
        ]
        for member in self.team_members:
            member.profile.role = Profile.ROLE_EMPLOYEE
            member.profile.team = "Team A"
            member.profile.save()

    def test_uploaded_leads_are_distributed_across_selected_team(self):
        self.client.force_login(self.admin)

        csv_content = (
            "name,mobile\n"
            "Lead One,9000000001\n"
            "Lead Two,9000000002\n"
            "Lead Three,9000000003\n"
            "Lead Four,9000000004\n"
        ).encode("utf-8")

        upload = SimpleUploadedFile("leads.csv", csv_content, content_type="text/csv")

        response = self.client.post(
            reverse("admin_dashboard"),
            data={"action": "assign_upload", "team": "Team A", "file": upload},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(TaskLead.objects.count(), 4)
        self.assertEqual(TaskLead.objects.filter(assigned_to=self.team_members[0]).count(), 2)
        self.assertEqual(TaskLead.objects.filter(assigned_to=self.team_members[1]).count(), 2)

    def test_admin_can_create_team_from_dashboard(self):
        self.client.force_login(self.admin)
        member = User.objects.create_user(username="emp3", password="pass123")
        member.profile.role = Profile.ROLE_EMPLOYEE
        member.profile.team = ""
        member.profile.save()

        response = self.client.post(
            reverse("admin_dashboard"),
            data={
                "action": "create_team",
                "team_name": "Team B",
                "employees": [member.id],
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        member.profile.refresh_from_db()
        self.assertEqual(member.profile.team, "Team B")

    def test_admin_can_create_employee_from_dashboard(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("admin_dashboard"),
            data={
                "action": "create_employee",
                "username": "emp_new",
                "password": "pass12345",
                "team": "Team C",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        employee = User.objects.get(username="emp_new")
        self.assertEqual(employee.profile.role, Profile.ROLE_EMPLOYEE)
        self.assertEqual(employee.profile.team, "Team C")
