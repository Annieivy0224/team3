from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models import Avg

class CustomUser(AbstractUser):
    is_student = models.BooleanField(default=False, verbose_name="是學生")
    is_teacher = models.BooleanField(default=False, verbose_name="是老師")
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name="個人頭像")

    def __str__(self):
        return self.username

class Course(models.Model):
    name = models.CharField(max_length=100, verbose_name="課程名稱")
    description = models.TextField(verbose_name="課程描述")
    teacher = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'is_teacher': True}, related_name='teaching_courses', verbose_name="授課教師")
    midterm_weight = models.PositiveIntegerField(default=40, verbose_name="期中考佔比(%)")
    final_weight = models.PositiveIntegerField(default=60, verbose_name="期末考佔比(%)")
    def __str__(self):
        return self.name

class Enrollment(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    midterm_score = models.FloatField(null=True, blank=True, verbose_name="期中分數")
    final_score = models.FloatField(null=True, blank=True, verbose_name="期末分數")
    final_grade = models.FloatField(null=True, blank=True, verbose_name="學期總成績")
    enrolled_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # 取得權重
        m_weight = self.course.midterm_weight
        f_weight = self.course.final_weight

        # 🔥 修正邏輯：
        # 只有當「期中」跟「期末」都有分數的時候，才計算總分
        if self.midterm_score is not None and self.final_score is not None:
            # 確保分數是數字型態 (float) 再計算
            m_score = float(self.midterm_score)
            f_score = float(self.final_score)
            
            self.final_grade = (m_score * m_weight / 100) + (f_score * f_weight / 100)
        else:
            # 如果缺任何一個分數，總分就留白 (或是你可以改成視為 0 分)
            self.final_grade = None

        super().save(*args, **kwargs)

class Comment(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    content = models.TextField(verbose_name="留言內容")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} on {self.course.name}"