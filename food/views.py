from django.shortcuts import render, redirect
from django.views import View
from django.contrib import messages
from .forms import FoodSearchForm
from .models import FoodSearch, FavoriteFoo
from utils.recommender import search_food, get_popular_foods, get_food_by_category


class IndexView(View):
    """Homepage with search form"""
    
    def get(self, request):
        form = FoodSearchForm()
        popular_foods = get_popular_foods(limit=6)
        
        context = {
            'form': form,
            'popular_foods': popular_foods
        }
        return render(request, 'food/index.html', context)
    
    def post(self, request):
        form = FoodSearchForm(request.POST)
        
        if form.is_valid():
            search_query = form.cleaned_data.get('search_query', '').strip()
            category = form.cleaned_data.get('category', 'all')
            spice_level = form.cleaned_data.get('spice_level', 'all')
            meal_time = form.cleaned_data.get('meal_time', 'all')
            budget = form.cleaned_data.get('budget', 'all')
            
            # Build filters dictionary
            filters = {
                'category': category,
                'spice_level': spice_level,
                'meal_time': meal_time,
                'budget': budget
            }
            
            # Search for food
            result = search_food(search_query, filters)
            
            # Save search query
            FoodSearch.objects.create(
                search_query=search_query or f"{category} food",
                search_type=category,
                results_count=result['count']
            )
            
            context = {
                'form': form,
                'result': result,
                'search_query': search_query,
                'filters': filters
            }
            return render(request, 'food/results.html', context)
        
        return render(request, 'food/index.html', {'form': form})


class CategoryView(View):
    """View foods by category"""
    
    def get(self, request, category):
        foods = get_food_by_category(category)
        
        context = {
            'category': category,
            'foods': foods,
            'count': len(foods)
        }
        return render(request, 'food/results.html', context)


class FoodDetailView(View):
    """View individual food item details"""
    
    def get(self, request, food_id):
        from utils.recommender import load_food_data
        foods = load_food_data()
        
        # Find food by ID
        food = None
        for item in foods:
            if item.get('id') == food_id:
                food = item
                break
        
        if not food:
            messages.error(request, 'Food item not found!')
            return redirect('food:index')
        
        # Get related foods (same category)
        related_foods = [f for f in foods if f.get('category') == food.get('category') and f.get('id') != food_id][:4]
        
        context = {
            'food': food,
            'related_foods': related_foods
        }
        return render(request, 'food/detail.html', context)


class ShopsView(View):
    """View all shop locations"""
    
    def get(self, request):
        from utils.recommender import load_food_data
        foods = load_food_data()
        
        # Extract unique locations/shops
        shops = {}
        for food in foods:
            location = food.get('location', 'Unknown')
            if location not in shops:
                shops[location] = {
                    'name': location.split(' - ')[0] if ' - ' in location else location,
                    'full_address': location,
                    'foods': [],
                    'categories': set()
                }
            shops[location]['foods'].append(food)
            shops[location]['categories'].add(food.get('category', 'other'))
        
        # Convert to list and add category list
        shop_list = []
        for loc, data in shops.items():
            data['categories'] = list(data['categories'])
            data['food_count'] = len(data['foods'])
            shop_list.append(data)
        
        # Sort by food count
        shop_list.sort(key=lambda x: x['food_count'], reverse=True)
        
        context = {
            'shops': shop_list,
            'total_shops': len(shop_list)
        }
        return render(request, 'food/shops.html', context)


class FavoritesView(View):
    """View and manage favorites"""
    
    def get(self, request):
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        
        favorites = FavoriteFoo.objects.filter(session_key=session_key)
        
        context = {
            'favorites': favorites
        }
        return render(request, 'food/favorites.html', context)
    
    def post(self, request):
        food_name = request.POST.get('food_name')
        food_category = request.POST.get('food_category')
        action = request.POST.get('action')
        
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        
        if action == 'add':
            FavoriteFoo.objects.get_or_create(
                session_key=session_key,
                food_name=food_name,
                defaults={'food_category': food_category}
            )
            messages.success(request, f'{food_name} added to favorites!')
        elif action == 'remove':
            FavoriteFoo.objects.filter(
                session_key=session_key,
                food_name=food_name
            ).delete()
            messages.success(request, f'{food_name} removed from favorites!')
        
        return redirect('food:favorites')
