from django.urls import path, include
from rest_framework.routers import DefaultRouter

from rest_framework import routers
from . import views

router = routers.DefaultRouter()
router.register(r'recipes', views.RecipeViewSet, basename='recipe')
router.register(r'categories', views.CategoryViewSet, basename='category')

urlpatterns = [
    # Frontend
    path('', views.index_view, name='home'),
    path('add/', views.add_recipe_view, name='add_recipe'),
    path('edit/<int:pk>/', views.edit_recipe_view, name='edit_recipe'),
    path('detail/<int:pk>/', views.detail_view, name='detail_recipe'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('myrecipes/', views.my_recipes_view, name='my_recipes'),
    path('recipe/delete/<int:pk>/', views.delete_recipe, name='delete_recipe'),
    path('api/my-recipes/', views.MyRecipesAPI.as_view(), name='api_my_recipes'),
    path('about/', views.about, name='about'),

    # API
    path('api/', include(router.urls)),
]
