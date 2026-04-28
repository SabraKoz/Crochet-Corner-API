import uuid
import base64
from django.core.files.base import ContentFile
from django.http import HttpResponseServerError
from django.contrib.auth.models import User
from rest_framework import serializers, status
from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from crochetapi.models import Project, ProjectType, ProjectLevel, ProjectLike, ProjectComment

class ProjectSerializer(serializers.ModelSerializer):

    class Meta:
        model = Project
        fields = (
            "id",
            "name",
            "instructions",
            "skeins",
            "weight",
            "hook",
            "image_path",
            "type",
            "level",
            "user"
        )
        depth = 2

class ProjectDetailSerializer(ProjectSerializer):
    is_liked = serializers.SerializerMethodField()

    class Meta(ProjectSerializer.Meta):
        fields = ProjectSerializer.Meta.fields + ("is_liked", "likes", "comments")
    
    def get_is_liked(self, obj):
        request = self.context.get("request")

        current_user = request.user

        is_it_liked = ProjectLike.objects.filter(user=current_user, project=obj.pk).exists()

        return is_it_liked

class Projects(ViewSet):
    permission_classes = (IsAuthenticatedOrReadOnly,)

    def list(self, request):

        projects = Project.objects.all()

        type = self.request.query_params.get("type", None)

        if type is not None:
            projects = projects.filter(type__id=type)

        level = self.request.query_params.get("level", None)

        if level is not None:
            projects = projects.filter(level__id=level)

        serializer = ProjectSerializer(projects, many=True, context={"request": request})

        return Response(serializer.data)
    
    def retrieve(self, request, pk=None):

        try:
            project = Project.objects.get(pk=pk)
            serializer = ProjectDetailSerializer(project, context={"request": request})
            return Response(serializer.data)
        except Project.DoesNotExist:
            return Response({"message": "Project does not exist"}, status=status.HTTP_404_NOT_FOUND)
        except Exception:
            return HttpResponseServerError()
        
    
