from django.http import HttpResponseServerError
from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from crochetapi.models import ProjectLevel

class ProjectLevelSerializer(serializers.ModelSerializer):

    class Meta:
        model = ProjectLevel
        fields = (
            "id",
            "name"
        )
        depth = 1

class ProjectLevels(ViewSet):
    permission_classes = (IsAuthenticatedOrReadOnly,)

    def list(self, request):

        project_level = ProjectLevel.objects.all()

        serializer = ProjectLevelSerializer(project_level, many=True, context={"request": request})

        return Response(serializer.data)
    
    def retrieve(self, request, pk=None):
        try:
            level = ProjectLevel.objects.get(pk=pk)
            serializer = ProjectLevelSerializer(level, context={"request": request})
            return Response(serializer.data)
        except Exception:
            return HttpResponseServerError()
