from django.contrib import admin
from django.conf import settings
from django.urls import include, path
from django.conf.urls.static import static
from crochetapi.views.register import register_user
from rest_framework import routers
from rest_framework.authtoken.views import obtain_auth_token
from crochetapi.models import *
from crochetapi.views import *

router = routers.DefaultRouter(trailing_slash=False)
router.register(r"users", Users, "user")
router.register(r"projects", Projects, "project")
router.register(r"projecttypes", ProjectTypes, "projecttype")
router.register(r"projectlevels", ProjectLevels, "projectlevel")
router.register(r"projectlikes", ProjectLikes, "projectlike")
router.register(r"projectcomments", ProjectComments, "projectcomment")

urlpatterns = [
    path("", include(router.urls)),
    path("register", register_user),
    path("login", login_user),
    path("api-token-auth", obtain_auth_token),
    path("api-auth", include("rest_framework.urls", namespace="rest_framework")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

