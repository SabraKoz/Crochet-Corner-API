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
        
    def create(self, request):

        data = request.data.copy()
        data["image_path"] = None

        serializer = ProjectSerializer(data=data, context={"request": request})

        errors = {}
        if not serializer.is_valid():
            errors = serializer.errors.copy()
        
        if "type" in data and data["type"] == "0":
            errors["type"] = ["Select a type"]

        if "level" in data and data["level"] == "0":
            errors["level"] = ["Select a level"]

        if errors:
            return Response(errors, status=status.HTTP_400_BAD_REQUEST)
        
        new_project = Project()
        new_project.name = request.data["name"]
        new_project.instructions = request.data["instructions"]
        new_project.skeins = request.data["skeins"]
        new_project.weight = request.data["weight"]
        new_project.hook = request.data["hook"]
        new_project.user = request.user

        try:
            project_type = ProjectType.objects.get(pk=request.data["type"])
        except ProjectType.DoesNotExist:
            return Response({"type": "Please select a type"}, status=status.HTTP_400_BAD_REQUEST)
        
        new_project.type = project_type

        try:
            project_level = ProjectLevel.objects.get(pk=request.data["level"])
        except ProjectLevel.DoesNotExist:
            return Response({"level": "Please select a level"}, status=status.HTTP_400_BAD_REQUEST)
        
        new_project.level = project_level

        if "image_path" in request.data:
            format, imgstr = request.data["image_path"].split(";base64,")
            ext = format.split("/")[-1]
            data = ContentFile(base64.b64decode(imgstr), name=f'{new_project.id}-{request.data["name"]}-{uuid.uuid4()}.{ext}',)
            new_project.image_path = data

        new_project.save()

        result_serializer = ProjectSerializer(new_project, context={"request": request})

        return Response(result_serializer.data, status=status.HTTP_201_CREATED)
    
    def update(self, request, pk=None):
        project = Project.objects.get(pk=pk)
        project.name = request.data["name"]
        project.instructions = request.data["instructions"]
        project.skeins = request.data["skeins"]
        project.weight = request.data["weight"]
        project.hook = request.data["hook"]
        project.user = request.user

        project_type = ProjectType.objects.get(pk=request.data["type"])
        project.type = project_type

        project_level = ProjectLevel.objects.get(pk=request.data["level"])
        project.level = project_level

        if "image_path" in request.data:
            format, imgstr = request.data["image_path"].split(";base64,")
            ext = format.split("/")[-1]
            data = ContentFile(base64.b64decode(imgstr), name=f'{project.id}-{request.data["name"]}-{uuid.uuid4()}.{ext}',)
            project.image_path = data

        project.save()

        return Response({}, status=status.HTTP_204_NO_CONTENT)
    
    def destroy(self, request, pk=None):
        try:
            project = Project.objects.get(pk=pk)
            project.delete()
            return Response({}, status=status.HTTP_204_NO_CONTENT)
        except Project.DoesNotExist:
            return Response({"message": "Project does not exist"}, status=status.HTTP_404_NOT_FOUND)
        
    @action(methods=["post", "delete"], detail=True)
    def like(self, request, pk=None):
        current_user = request.user
        project = Project.objects.get(pk=pk)

        if request.method == "POST":
            project_like = ProjectLike()
            project_like.user = current_user
            project_like.project = project

            project_like.save()

            return Response(None, status=status.HTTP_201_CREATED)
        
        if request.method == "DELETE":
            try:
                project_like = ProjectLike.objects.get(user=current_user, project=pk)
                project_like.delete()

                return Response({}, status=status.HTTP_204_NO_CONTENT)
            
            except ProjectLike.DoesNotExist:
                return Response({"message": "ProjectLike does not exist"}, status=status.HTTP_404_NOT_FOUND)
            
        return Response({}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
        
    @action(methods=["get"], detail=False)
    def liked(self, request):
        current_user = request.user

        if request.method == "GET":
            try:
                liked_projects = Project.objects.filter(likes__user=current_user)
                json_likes = ProjectSerializer(liked_projects, many=True, context={"request": request})

                return Response(json_likes.data, status=status.HTTP_200_OK)
            
            except Exception:
                return HttpResponseServerError()
            
        return Response({}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
    
    @action(methods=["post", "delete"], detail=True)
    def comment(self, request, pk=None):
        current_user = request.user
        project = Project.objects.get(pk=pk)

        if request.method == "POST":
            comment_text = request.data["comment"]

            ProjectComment.objects.create(user=current_user, project=project, comment=comment_text)

            return Response({"message": "comment added"}, status=status.HTTP_201_CREATED)
            
        if request.method == "DELETE":
            try:
                project_comment = ProjectComment.objects.get(user=current_user, project=project)
                project_comment.delete()
                return Response({"message": "comment deleted"}, status=status.HTTP_200_OK)
            
            except ProjectComment.DoesNotExist:
                return Response({"comment not found"}, status=status.HTTP_404_NOT_FOUND)
            
        return Response({}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
    
    @action(methods=["put", "delete"], detail=True, url_path="comment/(?P<comment_id>[^/.]+)")
    def update_comment(self, request, pk=None, comment_id=None):
        current_user = request.user
        project = Project.objects.get(pk=pk)

        try:
            project_comment = ProjectComment.objects.get(pk=comment_id, user=current_user, project=project)
        except ProjectComment.DoesNotExist:
            return Response({"message": "comment not found"}, status=status.HTTP_404_NOT_FOUND)
        
        if request.method == "PUT":
            project_comment.comment = request.data["comment"]
            project_comment.save()
            return Response({"message": "comment updated"}, status=status.HTTP_200_OK)
        
        if request.method == "DELETE":
            project_comment.delete()
            return Response({"message": "comment deleted"}, status=status.HTTP_200_OK)
