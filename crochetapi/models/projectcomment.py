from django.db import models
from django.contrib.auth.models import User

class ProjectComment(models.Model):
    project = models.ForeignKey("Project", on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.CharField(max_length=100)

    class Meta:
        verbose_name = ("projectcomment")
        verbose_name_plural = ("projectcomments")
    
    def __str__(self):
        return self.comment
