from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Course, Enrollment, Comment

# 1. 自訂使用者管理
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_teacher', 'is_student', 'is_staff', 'is_active')
    list_filter = ('is_teacher', 'is_student', 'is_staff', 'is_active')
    
    fieldsets = UserAdmin.fieldsets + (
        ('自訂角色與資料', {'fields': ('is_student', 'is_teacher', 'avatar')}),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('自訂角色與資料', {'fields': ('is_student', 'is_teacher', 'avatar')}),
    )

# 2. 選課紀錄內嵌
# 注意：這裡原本可能寫錯，正確是 admin.TabularInline (沒有 .site)
class EnrollmentInline(admin.TabularInline):
    model = Enrollment
    extra = 1
    autocomplete_fields = ['student']

# 3. 課程管理
# 修正重點：這裡是 admin.ModelAdmin，不是 admin.site.ModelAdmin
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'teacher', 'student_count_display')
    search_fields = ('name', 'teacher__username')
    list_filter = ('teacher',)
    inlines = [EnrollmentInline]

    def student_count_display(self, obj):
        return obj.enrollment_set.count()
    student_count_display.short_description = "修課人數"

# 4. 選課/成績管理
# 修正重點：這裡是 admin.ModelAdmin
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('course', 'student', 'midterm_score', 'final_score', 'calculate_grade_display')
    list_filter = ('course', 'student')
    search_fields = ('student__username', 'course__name')
    list_editable = ('midterm_score', 'final_score')

    def calculate_grade_display(self, obj):
        grade = obj.final_grade
        return f"{grade:.1f}" if grade is not None else "-"
    calculate_grade_display.short_description = "目前總成績"

# 5. 留言管理
# 修正重點：這裡是 admin.ModelAdmin
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'short_content', 'created_at')
    list_filter = ('created_at', 'course')
    search_fields = ('content', 'user__username')

    def short_content(self, obj):
        return obj.content[:30] + "..." if len(obj.content) > 30 else obj.content
    short_content.short_description = "留言摘要"

# 註冊模型 (這裡才需要用到 admin.site)
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Course, CourseAdmin)
admin.site.register(Enrollment, EnrollmentAdmin)
admin.site.register(Comment, CommentAdmin)