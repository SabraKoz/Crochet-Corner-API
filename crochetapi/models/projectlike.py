from django.db import models
from django.contrib.auth.models import User

class ProjectLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="liked_projects")
    project = models.ForeignKey("Project", on_delete=models.CASCADE, related_name="likes")
