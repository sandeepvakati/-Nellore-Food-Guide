from django.db import models
from django.contrib.auth.models import User


class FoodSearch(models.Model):
    """Store user search queries for analytics"""
    search_query = models.CharField(max_length=255)
    search_type = models.CharField(max_length=50, blank=True)
    results_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Food Searches'
    
    def __str__(self):
        return f"{self.search_query} ({self.results_count} results)"


class FavoriteFoo(models.Model):
    """Store user favorite food items"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    session_key = models.CharField(max_length=100, blank=True)
    food_name = models.CharField(max_length=255)
    food_category = models.CharField(max_length=50)
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-added_at']
        unique_together = ['session_key', 'food_name']
    
    def __str__(self):
        return self.food_name


class SpecialDiet(models.Model):
    """Dietary requirements like Vegan, Gluten-Free, Spicy"""
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class FoodEntry(models.Model):
    """A demonstration model to show ManyToMany relationships"""
    name = models.CharField(max_length=200)
    # This ManyToManyField is what allows the dual-selector widget
    diets = models.ManyToManyField(SpecialDiet, blank=True)

    class Meta:
        verbose_name_plural = 'Food Entries'

    def __str__(self):
        return self.name
