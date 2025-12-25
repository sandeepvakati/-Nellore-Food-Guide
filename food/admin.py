from django.contrib import admin
from .models import FoodSearch, FavoriteFoo, SpecialDiet, FoodEntry


@admin.register(SpecialDiet)
class SpecialDietAdmin(admin.ModelAdmin):
    list_display = ['name']


@admin.register(FoodEntry)
class FoodEntryAdmin(admin.ModelAdmin):
    list_display = ['name']
    # This is the magic line that creates the dual-selector widget!
    filter_horizontal = ('diets',)


@admin.register(FoodSearch)
class FoodSearchAdmin(admin.ModelAdmin):
    list_display = ['search_query', 'search_type', 'results_count', 'created_at']
    list_filter = ['search_type', 'created_at']
    search_fields = ['search_query']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(FavoriteFoo)
class FavoriteFoodAdmin(admin.ModelAdmin):
    list_display = ['food_name', 'food_category', 'user', 'added_at']
    list_filter = ['food_category', 'added_at']
    search_fields = ['food_name']
    readonly_fields = ['added_at']
