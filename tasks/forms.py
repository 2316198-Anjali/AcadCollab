from django import forms
from django.contrib.auth.models import User
from .models import Task


class TaskCreateForm(forms.ModelForm):
    due_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )

    class Meta:
        model = Task
        fields = ['title', 'description', 'priority', 'due_date', 'assigned_to']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter task title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Write task details',
                'rows': 4
            }),
            'priority': forms.Select(attrs={
                'class': 'form-control'
            }),
            'assigned_to': forms.Select(attrs={
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        project = kwargs.pop('project', None)
        super().__init__(*args, **kwargs)

        if project:
            member_ids = project.memberships.filter(
                is_active=True
            ).values_list('user_id', flat=True)

            self.fields['assigned_to'].queryset = User.objects.filter(id__in=member_ids)
            self.fields['assigned_to'].required = False

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if not title:
            raise forms.ValidationError("Task title cannot be empty.")
        return title


class TaskReassignForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['assigned_to']
        widgets = {
            'assigned_to': forms.Select(attrs={
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        project = kwargs.pop('project', None)
        super().__init__(*args, **kwargs)

        if project:
            member_ids = project.memberships.filter(
                is_active=True
            ).values_list('user_id', flat=True)

            self.fields['assigned_to'].queryset = User.objects.filter(id__in=member_ids)
            self.fields['assigned_to'].required = False