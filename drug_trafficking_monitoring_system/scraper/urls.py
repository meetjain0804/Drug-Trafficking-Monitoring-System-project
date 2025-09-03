from django.urls import path
from .import views

urlpatterns = [
     path('alerts/',views.alert_list,name='alert_list'),
    path('send-test-email/', views.send_test_email, name='send_test_email'),
    path('dashboard/',views.dashboard,name='dashboard'),
    path('alerts/exports/csv',views.export_alerts_csv,name='export_alerts_csv'),
    path('download_pdf/', views.download_pdf_report, name='download_pdf'),
]
