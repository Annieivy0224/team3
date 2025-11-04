from django.contrib import admin
from django.urls import path

from . import views

urlpatterns = [
    path ('', views.index , name = 'index'),
    path ('add_course', views.add_course , name = 'add_course'),
    path('course/<int:C_pk>',views.course,name='course'),
    path('delete_course/<int:C_pk>/',views.delete_course,name='delete_course')
]
