from django import forms
from .models import Project
class ProjectCreateForm(forms.ModelForm):
    deadline = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )
    class Meta:
        model = Project
        fields = [
            'title',
            'team_size',
            'supervisor_name',
            'deadline',
            'description',
            'category',
            'supervisor_email',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Enter project title',
                'class': 'form-control'
            }),
            'team_size': forms.NumberInput(attrs={
                'placeholder': 'Enter expected team size',
                'min': 1,
                'class': 'form-control'
            }),
            'supervisor_name': forms.TextInput(attrs={
                'placeholder': 'Enter supervisor name',
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Write a short description of the project',
                'rows': 5,
                'class': 'form-control'
            }),
            'category': forms.Select(attrs={
                'class': 'form-control'
            }),
            'supervisor_email': forms.EmailInput(attrs={
                'placeholder': 'Enter supervisor email (optional)',
                'class': 'form-control'
            }),
        }
class JoinProjectForm(forms.Form):
    join_code = forms.CharField(
        max_length=12,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter invite / join code',
            'class': 'form-control'
        })
    )