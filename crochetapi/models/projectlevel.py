from django.db import models

class ProjectLevel(models.Model):
    name = models.CharField(max_length=50)

    class Meta:
        verbose_name = ("projectlevel")
        verbose_name_plural = ("projectlevels")
