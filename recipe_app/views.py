from rest_framework import viewsets, permissions
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import Recipe, Category
from .serializers import RecipeSerializer, CategorySerializer
from .permissions import IsOwnerOrReadOnly
from datetime import datetime

# API Views
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

class RecipeViewSet(viewsets.ModelViewSet):
    queryset = Recipe.objects.all().order_by('-created_at')
    serializer_class = RecipeSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def perform_destroy(self, instance):
        instance.delete()

# Frontend Views
def index_view(request):
    recipes = Recipe.objects.filter(is_active=True)
    categories = Category.objects.all()
    return render(request, 'index.html', {'recipes': recipes, 'categories': categories})

def detail_view(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    return render(request, 'detail.html', {'recipe': recipe})

@login_required
def add_recipe_view(request):
    categories = Category.objects.all()
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        image = request.FILES.get('image')
        ingredients = request.POST.get('ingredients')
        instructions = request.POST.get('instructions')
        category_id = request.POST.get('category')

        category = Category.objects.filter(id=category_id).first() if category_id and category_id.isdigit() else None

        if not category:
            category_name = category_id
            category, _ = Category.objects.get_or_create(name=category_name)

        Recipe.objects.create(
            title=title,
            description=description,
            image=image,
            ingredients=ingredients,
            instructions=instructions,
            category=category,
            created_by=request.user
        )
        return redirect('home')
    return render(request, 'add_edit.html', {'action': 'Add', 'categories': categories})

@login_required
def edit_recipe_view(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk, created_by=request.user)
    categories = Category.objects.all()
    if request.method == 'POST':
        recipe.title = request.POST.get('title')
        recipe.description = request.POST.get('description')
        if request.FILES.get('image'):
            recipe.image = request.FILES.get('image')
        recipe.ingredients = request.POST.get('ingredients')
        recipe.instructions = request.POST.get('instructions')
        category_id = request.POST.get('category')

        category = Category.objects.filter(id=category_id).first() if category_id and category_id.isdigit() else None
        if not category:
            category_name = category_id
            category, _ = Category.objects.get_or_create(name=category_name)
        recipe.category = category

        recipe.save()
        return redirect('home')
    return render(request, 'add_edit.html', {'action': 'Edit', 'recipe': recipe, 'categories': categories})

@login_required
def delete_recipe(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk, created_by=request.user)
    if request.method == 'POST':
        recipe.delete()
        return redirect('home')
    return redirect('recipe_detail', pk=pk)

def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        uname = request.POST.get("uname")
        umail = request.POST.get("umail")
        upass = request.POST.get("upass")
        ucpass = request.POST.get("ucpass")
        context = {}

        if not uname or not umail or not upass or not ucpass:
            context['errmsg'] = "Fields cannot be empty"
        elif uname.isnumeric():
            context['errmsg'] = "Username cannot be a number"
        elif len(upass) < 6:
            context['errmsg'] = "Password must be at least 6 characters long"
        elif upass != ucpass:
            context['errmsg'] = "Password and Confirm Password do not match"
        else:
            try:
                User.objects.create_user(username=uname, email=umail, password=upass)
                context['success'] = "User created successfully! Please log in."
                return render(request, 'login.html', context)
            except Exception:
                context['errmsg'] = "Username already exists"

        return render(request, 'register.html', context)

    return render(request, 'register.html')

def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        uname = request.POST.get("uname")
        upass = request.POST.get("upass")
        context = {}

        if not uname or not upass:
            context['errmsg'] = "Fields cannot be empty"
        else:
            user = authenticate(username=uname, password=upass)
            if user:
                login(request, user)
                return redirect('home')
            else:
                context['errmsg'] = "Invalid username or password"

        return render(request, 'login.html', context)

    return render(request, 'login.html')

def user_logout(request):
    logout(request)
    return redirect('home')

# API endpoint: return recipes of logged-in user
class MyRecipesAPI(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, format=None):
        user = request.user
        qs = Recipe.objects.filter(created_by=user).order_by('-created_at')
        serializer = RecipeSerializer(qs, many=True, context={'request': request})
        return Response(serializer.data)

@login_required
def my_recipes_view(request):
    user = request.user
    recipes = Recipe.objects.filter(created_by=user).order_by('-created_at')
    context = {
        'recipes': recipes
    }
    return render(request, 'myrecipe.html', context)

def about(request):
    return render(request, 'about.html', {'year': datetime.now().year})
