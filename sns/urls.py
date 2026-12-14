from django.urls import path
from . import views

urlpatterns = [
    path('', views.timeline, name='timeline'),
    path('post/<int:pk>/', views.post_detail, name='post_detail'),
    path('post/create/', views.post_create, name='post_create'),
    path('post/<int:pk>/edit/', views.post_edit, name='post_edit'),
    path('post/<int:pk>/delete/', views.post_delete, name='post_delete'),
    
    # ★ここに追加します★
    path('post/<int:pk>/like/', views.like_post, name='like_post'),
    
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('api/dog/', views.dog_api, name='dog_api'),
    path('api/poke/', views.poke_api, name='poke_api'),
    path('api/zip/', views.zip_api, name='zip_api'),
]