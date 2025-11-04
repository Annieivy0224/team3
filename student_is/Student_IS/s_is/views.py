from django.contrib import messages

from django.shortcuts import get_object_or_404, redirect, render
from .models import ClassNames

# GET all
def index(request):
    data = ClassNames.objects.all()
    return render(request, 'index.html', {'names':data})

# GET BY 唯一辨識碼ID(pk)
def course(request, C_pk):
    data = get_object_or_404(ClassNames, pk = C_pk)
    return render(request, 'course.html', {'course':data})

# POST 
def add_course(request):
    if request.method == 'POST':
        name = request.POST.get('name') # 從input拿到使用者輸入的值
        C_pk = request.POST.get('pk')
        ClassNames.objects.create(title = name, pk = C_pk)
        return redirect('index') # 自動導向(回index)
    return render(request, 'add_course.html')

# DELETE BY ID(pk)
def delete_course(request, C_pk):
    # 找出刪掉的課程
    target = get_object_or_404(ClassNames, pk = C_pk)
    target.delete()
    messages.success(request, '退選成功')
    return redirect('index') # 自動導向(回index)