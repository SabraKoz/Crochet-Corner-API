from django.db import models
from django.contrib.auth.models import User
from .projecttype import ProjectType
from .projectlevel import ProjectLevel

class Project(models.Model):
    name = models.CharField(max_length=100,)
    instructions = models.CharField(max_length=1000,)
    skeins = models.IntegerField()
    weight = models.IntegerField()
    hook = models.CharField(max_length=20,)
    image_path = models.ImageField(upload_to="projects", height_field=None, width_field=None, max_length=None, null=True,)
    type = models.ForeignKey(ProjectType, on_delete=models.DO_NOTHING, related_name="projects")
    level = models.ForeignKey(ProjectLevel, on_delete=models.DO_NOTHING, related_name="projects")
    user = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name="projects")

    class Meta:
        verbose_name = "project"
        verbose_name_plural = "projects"
