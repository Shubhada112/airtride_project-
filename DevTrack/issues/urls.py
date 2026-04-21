from django.urls import path

from .views import issues_api, reporters_api

urlpatterns = [
    path("reporters/", reporters_api, name="reporters_api"),
    path("issues/", issues_api, name="issues_api"),
]
