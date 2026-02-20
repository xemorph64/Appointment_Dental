from django.urls import path
from . import views

urlpatterns = [
    path('', views.NotificationLogListView.as_view(), name='notification_list'),
    path('failed/', views.FailedNotificationsView.as_view(), name='failed_notifications'),
]
