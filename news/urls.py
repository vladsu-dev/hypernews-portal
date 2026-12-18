from django.urls import path

from . import views

urlpatterns = [
    path('', views.coming_soon, name='coming_soon'),
    path('news/', views.news_list, name='news_list'),
    path('news/create/', views.create_news, name='create_news'),
    path('news/<int:post_id>/', views.article, name='article'),
]
