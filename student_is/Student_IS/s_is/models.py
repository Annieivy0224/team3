from django.db import models

class ClassNames(models.Model):
    title = models.CharField(max_length=200, verbose_name="科目")
    score = models.IntegerField(default=0, verbose_name="分數")
    avg = models.IntegerField(default=0, verbose_name="平均分數")

    teacher = models.CharField(max_length=200, verbose_name="任課老師")
    id = models.IntegerField(primary_key=True, verbose_name="ID")
    name = models.CharField(max_length=200, verbose_name="學生姓名")
    studentbook = models.CharField(max_length=200, verbose_name="學生名單")
    score1 = models.IntegerField(default=0, verbose_name="期中分數")
    score2 = models.IntegerField(default=0, verbose_name="期末分數")