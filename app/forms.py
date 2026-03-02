import csv
from io import TextIOWrapper

from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User

from .models import Profile, TaskLead


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={"class": "input"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class": "input"}))


class ExcelUploadForm(forms.Form):
    team = forms.ChoiceField(choices=[])
    file = forms.FileField(help_text="Upload .xlsx or .csv with columns: name, mobile")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        team_values = list(
            Profile.objects.filter(role=Profile.ROLE_EMPLOYEE)
            .exclude(team="")
            .order_by("team")
            .values_list("team", flat=True)
            .distinct()
        )
        if team_values:
            self.fields["team"].choices = [(team, team) for team in team_values]
        else:
            self.fields["team"].choices = [("", "Create a team first")]
        self.fields["team"].widget.attrs.update({"class": "input"})
        self.fields["file"].widget.attrs.update({"class": "input"})


class TeamCreateForm(forms.Form):
    team_name = forms.CharField(max_length=100)
    employees = forms.ModelMultipleChoiceField(
        queryset=User.objects.none(),
        widget=forms.SelectMultiple(attrs={"class": "input"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["employees"].queryset = User.objects.filter(
            profile__role=Profile.ROLE_EMPLOYEE
        ).order_by("username")
        self.fields["team_name"].widget.attrs.update(
            {"class": "input", "placeholder": "Team A"}
        )


class EmployeeCreateForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput())
    team = forms.CharField(max_length=100, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update({"class": "input", "placeholder": "emp01"})
        self.fields["password"].widget.attrs.update({"class": "input"})
        self.fields["team"].widget.attrs.update({"class": "input", "placeholder": "Team A"})

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already exists.")
        return username


class SingleAssignForm(forms.Form):
    employee = forms.ModelChoiceField(queryset=User.objects.none())
    lead_name = forms.CharField(max_length=255)
    mobile_no = forms.CharField(max_length=20)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["employee"].queryset = User.objects.filter(
            profile__role=Profile.ROLE_EMPLOYEE
        ).order_by("username")
        self.fields["employee"].widget.attrs.update({"class": "input"})
        self.fields["lead_name"].widget.attrs.update(
            {"class": "input", "placeholder": "Customer Name"}
        )
        self.fields["mobile_no"].widget.attrs.update(
            {"class": "input", "placeholder": "9876543210"}
        )

    def clean_mobile_no(self):
        mobile = str(self.cleaned_data["mobile_no"]).strip()
        if TaskLead.objects.filter(mobile_no=mobile).exists():
            raise forms.ValidationError("This mobile number is already assigned.")
        return mobile


class TaskUpdateForm(forms.ModelForm):
    class Meta:
        model = TaskLead
        fields = ["status", "notes"]
        widgets = {
            "status": forms.Select(attrs={"class": "input"}),
            "notes": forms.Textarea(attrs={"class": "input", "rows": 2}),
        }


def iter_uploaded_rows(upload):
    filename = (upload.name or "").lower()
    if filename.endswith(".csv"):
        wrapped = TextIOWrapper(upload.file, encoding="utf-8")
        reader = csv.DictReader(wrapped)
        for row in reader:
            yield row
        return

    if filename.endswith(".xlsx"):
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise forms.ValidationError(
                "openpyxl is required for .xlsx files. Install it with: pip install openpyxl"
            ) from exc

        wb = load_workbook(upload, read_only=True, data_only=True)
        ws = wb.active
        rows = ws.iter_rows(values_only=True)
        headers = next(rows, None)
        if not headers:
            return
        normalized = [str(h or "").strip().lower().replace(" ", "_") for h in headers]
        for values in rows:
            data = {}
            for idx, header in enumerate(normalized):
                data[header] = values[idx] if idx < len(values) else ""
            yield data
        return

    raise forms.ValidationError("Unsupported file. Upload .xlsx or .csv")
