from django.urls import path
from .import views

urlpatterns = [
    path('',views.resume_list, name='resume-list'),
    path('upload/', views.upload_resume, name='upload-resume'),
]
