from django.contrib import admin
from django.urls import path, include

# 👇 1. 這兩行一定要有，不然會報錯導致伺服器啟動失敗
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('s_is.urls')),
]

# 👇 2. 這段是用來顯示圖片的，必須放在 urlpatterns 下面，且縮排要靠左
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)