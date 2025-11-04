from django.contrib import admin
from .models import ClassNames

@admin.register(ClassNames)
class ClassNamesAdmin(admin.ModelAdmin):
    list_display = ['title', 'score', 'avg', 'teacher', 'id', 'name', 'studentbook', 'score1', 'score2']
    search_fields = ['title', 'score', 'avg', 'teacher', 'id', 'name', 'studentbook', 'score1', 'score2']
