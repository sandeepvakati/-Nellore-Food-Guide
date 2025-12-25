"""
Nellore Street Food Recommender Engine
Smart search and filtering system
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Common search term aliases/synonyms for better matching
SEARCH_ALIASES = {
    'chilli': ['chili', 'chilli', 'chilies', 'spicy', '65', 'chicken 65'],
    'chilli chicken': ['chicken 65', 'chicken fry', 'apollo fish'],
    'chicken': ['chicken', 'kodi', 'natu kodi', 'murgh'],
    'sweet': ['sweet', 'dessert', 'mithai', 'pootharekulu', 'laddu', 'jangri', 'gulab jamun'],
    'fish': ['fish', 'chepala', 'apollo', 'seafood', 'meen'],
    'prawn': ['prawn', 'prawns', 'royyala', 'shrimp', 'royya'],
    'dosa': ['dosa', 'dosai', 'aapam', 'pesarattu', 'karam dosa'],
    'idli': ['idli', 'idly', 'tiffin', 'breakfast'],
    'biryani': ['biryani', 'biriyani', 'dum', 'kovur', 'chitti garam'],
    'coffee': ['coffee', 'filter coffee', 'kaapi'],
    'crab': ['crab', 'peetalu', 'crab masala'],
    'breakfast': ['breakfast', 'tiffin', 'morning', 'idli', 'dosa', 'vada'],
    'snack': ['snack', 'snacks', 'bajji', 'pakoda', 'punugulu', 'mixture', 'chaat'],
    'curry': ['curry', 'pulusu', 'iguru', 'gravy', 'masala'],
    'starter': ['starter', 'appetizer', 'fry', '65', 'apollo'],
    'jalebi': ['jalebi', 'jangri', 'jangiri'],
    'ice cream': ['ice cream', 'icecream', 'kulfi', 'falooda', 'frozen', 'cold dessert', 'babu'],
    'kulfi': ['kulfi', 'ice cream', 'icecream', 'frozen dessert'],
    'babu': ['babu', 'babu ice creams', 'ice cream', 'kulfi', 'falooda'],
    'bonda': ['bonda', 'bondas', 'mysore bonda', 'aloo bonda', 'ulli bonda', 'bread bonda'],
}


def load_food_data():
    """Load food data from JSON"""
    json_path = BASE_DIR / 'data' / 'nellore_food.json'
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('street_food', [])
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error loading food data: {e}")
        return []


def expand_query(query):
    """Expand query with aliases for better matching"""
    query_lower = query.lower().strip()
    expanded = [query_lower]
    
    # Add aliases
    for key, aliases in SEARCH_ALIASES.items():
        if key in query_lower or query_lower in key:
            expanded.extend(aliases)
    
    # Also check if query matches any alias
    for key, aliases in SEARCH_ALIASES.items():
        for alias in aliases:
            if query_lower in alias or alias in query_lower:
                expanded.append(key)
                expanded.extend(aliases)
    
    return list(set(expanded))  # Remove duplicates


def search_food(query, filters=None):
    """
    Advanced food search with multiple filters
    
    Args:
        query (str): Search query
        filters (dict): Filter options (category, spice_level, meal_time, budget)
    
    Returns:
        dict: Search results with metadata
    """
    foods = load_food_data()
    query_lower = query.lower().strip() if query else ''
    filters = filters or {}
    
    # Expand query with aliases
    search_terms = expand_query(query) if query_lower else []
    
    results = []
    
    for food in foods:
        match_score = 0
        
        # Text search in multiple fields
        if search_terms:
            searchable = f"{food['name']} {food['description']} {food.get('type', '')} {food['location']} {food.get('speciality', '')} {food.get('ingredients', '')}".lower()
            
            # Check each search term
            for term in search_terms:
                if term in searchable:
                    match_score += 10
                    if term in food['name'].lower():
                        match_score += 5  # Higher score for name match
                    break  # Found a match, no need to check more
            
            # Also check individual words from query
            query_words = query_lower.split()
            for word in query_words:
                if len(word) >= 3 and word in searchable:  # Min 3 chars
                    match_score += 3
        
        # Category filter
        category_filter = filters.get('category', 'all')
        if category_filter != 'all':
            if category_filter == 'veg' and food.get('veg'):
                match_score += 5
            elif category_filter == 'non-veg' and not food.get('veg'):
                match_score += 5
            elif category_filter in food['category'] or category_filter in food.get('type', ''):
                match_score += 5
            elif query_lower and match_score > 0:
                pass  # Keep in results if text matches
            else:
                continue  # Skip if doesn't match category
        
        # Spice level filter
        spice_filter = filters.get('spice_level', 'all')
        if spice_filter != 'all':
            if spice_filter in food['spice_level']:
                match_score += 3
            elif query_lower and match_score > 5:
                pass  # Keep if strong text match
            else:
                continue
        
        # Meal time filter
        time_filter = filters.get('meal_time', 'all')
        if time_filter != 'all':
            if time_filter in food['popular_time']:
                match_score += 3
            elif query_lower and match_score > 5:
                pass
            else:
                continue
        
        # Budget filter
        budget_filter = filters.get('budget', 'all')
        if budget_filter != 'all':
            price_str = food['price_range'].replace('₹', '').split('-')[0].strip()
            try:
                price = int(price_str)
                if budget_filter == 'cheap' and price < 100:
                    match_score += 3
                elif budget_filter == 'medium' and 100 <= price <= 200:
                    match_score += 3
                elif budget_filter == 'expensive' and price > 200:
                    match_score += 3
                elif query_lower and match_score > 5:
                    pass
                else:
                    continue
            except ValueError:
                pass
        
        # Add to results if has any match
        if match_score > 0 or (not query_lower and category_filter == 'all'):
            results.append({
                'food': food,
                'match_score': match_score
            })
    
    # Sort by match score and rating
    results.sort(key=lambda x: (x['match_score'], x['food'].get('rating', 0)), reverse=True)
    matched_foods = [r['food'] for r in results]
    
    return {
        'found': len(matched_foods) > 0,
        'count': len(matched_foods),
        'foods': matched_foods,
        'query': query,
        'filters_applied': filters
    }


def get_popular_foods(limit=10):
    """Get most popular/highly rated foods"""
    foods = load_food_data()
    sorted_foods = sorted(foods, key=lambda x: x.get('rating', 0), reverse=True)
    return sorted_foods[:limit]


def get_food_by_category(category):
    """Get all foods in a specific category"""
    foods = load_food_data()
    
    if category == 'veg':
        return [f for f in foods if f.get('veg')]
    elif category == 'non-veg':
        return [f for f in foods if not f.get('veg')]
    else:
        return [f for f in foods if category in f['category'] or category in f.get('type', '')]


def get_food_by_budget(max_price):
    """Get foods within budget"""
    foods = load_food_data()
    affordable = []
    
    for food in foods:
        try:
            price_str = food['price_range'].replace('₹', '').split('-')[0].strip()
            price = int(price_str)
            if price <= max_price:
                affordable.append(food)
        except ValueError:
            continue
    
    return affordable
