from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    
    # 認證
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    
    # 管理員
    path('staff/create-teacher/', views.admin_create_teacher, name='admin_create_teacher'),
    
    # 課程一般功能
    path('courses/', views.course_list, name='course_list'),
    path('courses/create/', views.create_course, name='create_course'), # Admin & Teacher
    path('courses/<int:course_id>/', views.course_detail, name='course_detail'),
    
    # 學生選課
    path('courses/<int:course_id>/add/', views.add_course, name='add_course'),
    path('courses/<int:course_id>/drop/', views.drop_course, name='drop_course'),
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/mycourse/', views.student_mycourse, name='student_mycourse'),
    
    # 教師儀表板 (只顯示課程列表)
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    # 🔥 新增：單一課程的評分頁面 (網址帶有 course_id)
    path('teacher/course/<int:course_id>/grade/', views.grade_course, name='grade_course'),
    path('teacher/course/<int:course_id>/update_weights/', views.update_course_weights, name='update_course_weights'),
    
    # 留言
    path('courses/<int:course_id>/comment/', views.add_comment, name='add_comment'),
    path('comments/<int:comment_id>/edit/', views.edit_comment, name='edit_comment'),
    path('comments/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),
]