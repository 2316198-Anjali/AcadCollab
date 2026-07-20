from django.conf import settings
from django.db import models
from django.utils.crypto import get_random_string
class Project(models.Model):
    CATEGORY_CHOICES = [
        ('software', 'Software Development'),
        ('research', 'Research Project'),
        ('database', 'Database Project'),
        ('networking', 'Networking Project'),
        ('ai', 'AI / ML Project'),
        ('other', 'Other'),
    ]
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('archived', 'Archived'),
        ('suspended', 'Suspended'),
    ]
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='software')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    team_size = models.PositiveIntegerField(default=1)

    supervisor_name = models.CharField(max_length=150, blank=True, null=True)
    supervisor_email = models.EmailField(blank=True, null=True)

    deadline = models.DateField(blank=True, null=True)
    join_code = models.CharField(max_length=12, unique=True, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_projects'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.join_code:
            self.join_code = self.generate_unique_join_code()
        super().save(*args, **kwargs)

    def generate_unique_join_code(self):
        while True:
            code = get_random_string(8).upper()
            if not Project.objects.filter(join_code=code).exists():
                return code


class ProjectMembership(models.Model):
    ROLE_CHOICES = [
        ('owner', 'Owner'),
        ('member', 'Member'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='project_memberships'
    )
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='memberships'
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member')
    joined_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('user', 'project')
        ordering = ['joined_at']

    def __str__(self):
        return f"{self.user.username} - {self.project.title} ({self.role})"