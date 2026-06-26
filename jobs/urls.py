from django.urls import path
from . import views

urlpatterns = [
    path('', views.job_list, name='job-list'),
    path('post/', views.post_job, name='post-job'),
    path('<int:job_id>/applicants/', views.job_applicants, name='job-applicants'),
    path('<int:job_id>/', views.job_detail, name='job-detail'),
]