from django import forms


class FoodSearchForm(forms.Form):
    """Form for food search with multiple filters"""
    
    CATEGORY_CHOICES = [
        ('all', 'All Categories'),
        ('veg', 'Vegetarian'),
        ('non-veg', 'Non-Vegetarian'),
        ('seafood', 'Seafood'),
        ('biryani', 'Biryani'),
        ('breakfast', 'Breakfast/Tiffin'),
        ('snacks', 'Snacks'),
        ('sweet', 'Sweets/Desserts'),
    ]
    
    SPICE_CHOICES = [
        ('all', 'Any Spice Level'),
        ('none', 'No Spice'),
        ('mild', 'Mild'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('very-high', 'Very Hot'),
    ]
    
    TIME_CHOICES = [
        ('all', 'Any Time'),
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snack', 'Snacks'),
    ]
    
    BUDGET_CHOICES = [
        ('all', 'Any Budget'),
        ('cheap', 'Budget-Friendly (Under ₹100)'),
        ('medium', 'Moderate (₹100-₹200)'),
        ('expensive', 'Premium (Above ₹200)'),
    ]
    
    search_query = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Search for biryani, dosa, seafood, Kovur biryani...',
            'id': 'searchQuery'
        }),
        label='What are you craving?',
        required=False
    )
    
    category = forms.ChoiceField(
        choices=CATEGORY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Category',
        required=False
    )
    
    spice_level = forms.ChoiceField(
        choices=SPICE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Spice Level',
        required=False
    )
    
    meal_time = forms.ChoiceField(
        choices=TIME_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Meal Time',
        required=False
    )
    
    budget = forms.ChoiceField(
        choices=BUDGET_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Budget',
        required=False
    )
