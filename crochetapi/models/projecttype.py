from django.db import models

class ProjectType(models.Model):
    name = models.CharField(max_length=50)

    class Meta:
        verbose_name = ("projecttype")
        verbose_name_plural = ("projecttypes")
