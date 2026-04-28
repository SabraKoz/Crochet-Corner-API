from django.http import HttpResponseServerError
from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from crochetapi.models import ProjectType

class ProjectTypeSerializer(serializers.ModelSerializer):

    class Meta:
        model = ProjectType
        fields = (
            "id",
            "name"
        )
        depth = 1

class ProjectTypes(ViewSet):
    permission_classes = (IsAuthenticatedOrReadOnly,)

    def list(self, request):

        project_type = ProjectType.objects.all()

        serializer = ProjectTypeSerializer(project_type, many=True, context={"request": request})

        return Response(serializer.data)
    
    def retrieve(self, request, pk=None):
        try:
            type = ProjectType.objects.get(pk=pk)
            serializer = ProjectTypeSerializer(type, context={"request": request})
            return Response(serializer.data)
        except Exception:
            return HttpResponseServerError()
