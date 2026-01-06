from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Avg
from .models import Course, Enrollment, Comment, CustomUser
from .forms import StudentSignUpForm, TeacherCreationForm, CourseForm, ProfileEditForm

# 權限檢查工具
def is_admin(user):
    return user.is_superuser

def is_teacher(user):
    return user.is_teacher

def is_student(user):
    return user.is_student

# 首頁與通用視圖
def home(request):
    return render(request, 'home.html') # 你可以建立一個簡單的首頁

# @login_required
# def course_list(request):
#     courses = Course.objects.all()
#     return render(request, 'courses/course_list.html', {'courses': courses})

@login_required
def course_list(request):
    courses = Course.objects.all()

    enrolled_course_ids = set()
    if request.user.is_authenticated and request.user.is_student:
        enrolled_course_ids = set(
            Enrollment.objects
            .filter(student=request.user)
            .values_list("course_id", flat=True)
        )

    return render(request, "courses/course_list.html", {
        "courses": courses,
        "enrolled_course_ids": enrolled_course_ids
    })

@login_required
def course_detail(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    comments = course.comments.all().order_by('-created_at')
    return render(request, 'courses/course_detail.html', {'course': course, 'comments': comments})

# === 帳號管理 ===

def register(request):
    if request.method == 'POST':
        form = StudentSignUpForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, '註冊成功，請登入！')
            return redirect('login')
    else:
        form = StudentSignUpForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def profile_edit(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, '個人資料已更新')
            return redirect('profile_edit')
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, 'users/profile_edit.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def admin_create_teacher(request):
    if request.method == 'POST':
        form = TeacherCreationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, '教師帳號建立成功')
            return redirect('home')
    else:
        form = TeacherCreationForm()
    return render(request, 'registration/register.html', {'form': form}) # 復用註冊模板，標題稍微改一下即可

# === 課程管理 (Admin & Teacher) ===

# s_is/views.py

@login_required
def create_course(request):
    # 這裡的寫法很重要：不要傳 teacher 進去，只傳 POST 資料
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            # 1. 先暫存，不要寫入資料庫 (commit=False)
            course = form.save(commit=False)
            
            # 2. 手動補上「授課教師」為目前登入者
            course.teacher = request.user 
            
            # 3. 真正存檔
            course.save()
            
            messages.success(request, '課程已成功開設！')
            return redirect('course_list')
    else:
        form = CourseForm() # GET 請求時，產生空白表單

    return render(request, 'courses/create_course.html', {'form': form})

# s_is/views.py

@login_required
def teacher_dashboard(request):
    # 檢查是否為老師
    if not request.user.is_teacher:
        return redirect('home')
        
    # 只要撈出自己開的課，不需要撈學生分數
    my_courses = Course.objects.filter(teacher=request.user)
    
    return render(request, 'teacher/dashboard.html', {
        'my_courses': my_courses
    })

@login_required
def grade_course(request, course_id):
    course = get_object_or_404(Course, id=course_id, teacher=request.user)
    
    if request.method == "POST":
        for enrollment in course.enrollment_set.all():
            # 1. 取得表單欄位名稱
            mid_key = f'mid_{enrollment.id}'
            final_key = f'final_{enrollment.id}'
            
            # 2. 取得資料 (這時候還是字串)
            mid_input = request.POST.get(mid_key)
            final_input = request.POST.get(final_key)
            
            # 3. 🔥 關鍵修正：將字串轉為浮點數 (Float)
            # 如果有輸入數字，就轉成 float；如果是空的，就設為 None
            if mid_input and mid_input.strip():
                enrollment.midterm_score = float(mid_input)
            else:
                enrollment.midterm_score = None

            if final_input and final_input.strip():
                enrollment.final_score = float(final_input)
            else:
                enrollment.final_score = None
                
            # 4. 呼叫 save()，這會觸發 models.py 裡的計算
            enrollment.save()
            
        messages.success(request, f'【{course.name}】成績已儲存成功！')
        return redirect('grade_course', course_id=course.id)

    return render(request, 'teacher/grade_course.html', {
        'course': course
    })

@login_required
def update_course_weights(request, course_id):
    course = get_object_or_404(Course, id=course_id, teacher=request.user)
    
    if request.method == "POST":
        try:
            mid_weight = int(request.POST.get('midterm_weight'))
            final_weight = int(request.POST.get('final_weight'))
            
            # 1. 檢查加總是否為 100
            if mid_weight + final_weight != 100:
                messages.error(request, '錯誤：期中與期末佔比相加必須等於 100%！')
                return redirect(request.path)
            else:
                # 2. 更新課程設定
                course.midterm_weight = mid_weight
                course.final_weight = final_weight
                course.save()
                
                # 3. 🔥 重要：重新計算所有學生的總成績
                # 呼叫 save() 會觸發 model 裡的計算公式
                for enrollment in course.enrollment_set.all():
                    enrollment.save()
                    
                messages.success(request, '配分權重已更新，並重新計算所有學生成績！')
                
        except ValueError:
            messages.error(request, '請輸入有效的數字！')
            
    # 修改完後，跳轉回原本的評分頁面
    return redirect('grade_course', course_id=course.id)

# === 學生選課與成績 ===

@login_required
@user_passes_test(is_student)
def add_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    enrollment, created = Enrollment.objects.get_or_create(student=request.user, course=course)
    if created:
        messages.success(request, f'成功加選 {course.name}')
    else:
        messages.warning(request, '你已經選過這門課了')
    return redirect('course_list')


@login_required
@user_passes_test(is_student)
def drop_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    Enrollment.objects.filter(student=request.user, course=course).delete()
    messages.success(request, f'已退選 {course.name}')
    return redirect('course_list')

@login_required
@user_passes_test(is_student)
def student_dashboard(request):
    enrollments = Enrollment.objects.filter(student=request.user)
    
    # 計算平均分數 (簡單邏輯：取所有已計算出的期末總成績的平均)
    valid_grades = [e.final_grade for e in enrollments if e.final_grade is not None]
    if valid_grades:
        semester_average = sum(valid_grades) / len(valid_grades)
    else:
        semester_average = 0

    return render(request, 'student/dashboard.html', {
        'enrollments': enrollments,
        'semester_average': semester_average
    })
    
@login_required
@user_passes_test(is_student)
def student_mycourse(request):
    enrollments = Enrollment.objects.filter(student=request.user)
    
    # 計算 
    valid_class = [e.course for e in enrollments if e.course is not None]
    if valid_class:
        semester_class = len(valid_class)
    else:
        semester_class = 0

    return render(request, 'student/mycourse.html', {
        'enrollments': enrollments,
        'semester_class': semester_class
    })

# === 留言功能 ===

@login_required
def add_comment(request, course_id):
    if request.method == "POST":
        course = get_object_or_404(Course, id=course_id)
        content = request.POST.get('content')
        if content:
            Comment.objects.create(user=request.user, course=course, content=content)
            messages.success(request, '留言已發布')
    return redirect('course_detail', course_id=course_id)

@login_required
def edit_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id, user=request.user)
    if request.method == "POST":
        content = request.POST.get('content')
        if content:
            comment.content = content
            comment.save()
            messages.success(request, '留言已修改')
    return redirect('course_detail', course_id=comment.course.id)

# s_is/views.py

@login_required
def delete_comment(request, comment_id):
    # 1. 取得該留言，並確保只有「留言本人」才能刪除
    comment = get_object_or_404(Comment, id=comment_id, user=request.user)
    
    # 2. 先把課程 ID 記下來 (因為等一下留言刪掉後，comment.course 可能會讀不到)
    course_id = comment.course.id
    
    # 3. 執行刪除動作 (通常建議用 POST 請求來觸發刪除)
    if request.method == "POST":
        comment.delete()  
        messages.success(request, '留言已刪除')
    
    # 4. 導回課程頁面
    return redirect('course_detail', course_id=course_id)