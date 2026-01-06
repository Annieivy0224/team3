from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Course, Comment

# 學生註冊表單
class StudentSignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'email', 'avatar')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_student = True
        if commit:
            user.save()
        return user

# 管理員新增教師表單
class TeacherCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'email', 'avatar')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_teacher = True
        if commit:
            user.save()
        return user

# 修改個人資料表單
class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'avatar')
        # widgets = {
        #     # FileInput 只會顯示「選擇檔案」按鈕，不會顯示「目前圖片」和「清除」
        #     'avatar': forms.FileInput(attrs={'class': 'form-control'}) 
        # }

# 課程表單
class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['name', 'description', 'midterm_weight', 'final_weight']

    def clean(self):
        cleaned_data = super().clean()
        mid = cleaned_data.get('midterm_weight')
        final = cleaned_data.get('final_weight')

        if mid is not None and final is not None:
            if mid + final != 100:
                raise forms.ValidationError("錯誤：期中考與期末考的佔比總和必須等於 100%！")
        
        return cleaned_data