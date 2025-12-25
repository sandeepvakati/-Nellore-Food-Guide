from django.urls import path
from .views import IndexView, CategoryView, FavoritesView, ShopsView, FoodDetailView

app_name = 'food'

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('food/<int:food_id>/', FoodDetailView.as_view(), name='food_detail'),
    path('category/<str:category>/', CategoryView.as_view(), name='category'),
    path('shops/', ShopsView.as_view(), name='shops'),
    path('favorites/', FavoritesView.as_view(), name='favorites'),
]
