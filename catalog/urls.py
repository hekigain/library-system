from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # ホームページ
    path('', views.home, name='home'),
    
    # 書籍関連
    path('book/<int:pk>/', views.book_detail, name='book_detail'),
    path('book/<int:pk>/checkout/', views.checkout_book, name='checkout_book'),
    path('book/<int:pk>/return/', views.return_book, name='return_book'),
    path('book/<int:pk>/reserve/', views.reserve_book, name='reserve_book'),

    # ユーザー認証
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # マイページ
    path('my_page/', views.my_page, name='my_page'),
    path('notification/read/<int:pk>/', views.mark_notification_as_read, name='read_notification'),
]