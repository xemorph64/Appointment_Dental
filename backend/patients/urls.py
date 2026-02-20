from django.urls import path
from . import views

urlpatterns = [
    path('', views.PatientListCreateView.as_view(), name='patient_list'),
    path('<int:pk>/', views.PatientDetailView.as_view(), name='patient_detail'),
    path('search/', views.PatientSearchView.as_view(), name='patient_search'),
    path('me/', views.MyProfileView.as_view(), name='my_profile'),
]
