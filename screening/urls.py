from django.urls import path
from . import views

app_name = 'screening'

urlpatterns = [
    path('screen/<int:resume_id>/', views.screen_resume_view, name='screen_resume'),
    path('analyze/', views.analyze_resume, name='analyze_resume'),
]