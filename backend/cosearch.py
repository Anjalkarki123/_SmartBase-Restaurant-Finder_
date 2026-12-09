from distance import (
   PRICE_VALUES,
   price_distance,
   rating_distance,
   get_cuisine_distance,
   get_closeness,
   get_tuple_closeness
)

MAX_CUISINE_DISTANCE = 3
MAX_PRICE_DISTANCE = 2
MAX_RATING_DISTANCE = 2

from distance import get_location_distance
MAX_LOCATION_DISTANCE = 50

from operator import itemgetter

def get_nearby_cities(connection, city, state):
   with connection.cursor() as cursor:
      cursor.execute("""
         SELECT city_id, latitude, longitude
         FROM city
         WHERE name = %s AND state = %s
      """, (city, state))

      target = cursor.fetchone()

      if target is None:
         return {}

      cursor.execute("""
         SELECT city_id, latitude, longitude
         FROM city
         WHERE latitude IS NOT NULL
         AND longitude IS NOT NULL
      """)

      cities = cursor.fetchall()

   nearby_cities = {target["city_id"]: 0.0}

   if target["latitude"] is None or target["longitude"] is None:
      return nearby_cities

   for current in cities:
      distance = get_location_distance(
         target["latitude"],
         target["longitude"],
         current["latitude"],
         current["longitude"]
      )

      if distance <= MAX_LOCATION_DISTANCE:
         nearby_cities[current["city_id"]] = distance

   return nearby_cities


def get_relaxed_candidates(connection, city, state):
   nearby_cities = get_nearby_cities(connection, city, state)

   if len(nearby_cities) == 0:
      return []

   placeholders = ", ".join(["%s"] * len(nearby_cities))

   query = f"""
      SELECT
         restaurant.restaurant_id AS id,
         restaurant.name,
         restaurant.rating,
         restaurant.price,
         restaurant.dining_options AS diningOptions,
         restaurant.cuisine_id,
         restaurant.city_id,
         cuisine.name AS cuisine,
         city.name AS city,
         city.state AS state
      FROM restaurant
      INNER JOIN cuisine
         ON restaurant.cuisine_id = cuisine.cuisine_id
      INNER JOIN city
         ON restaurant.city_id = city.city_id
      WHERE restaurant.city_id IN ({placeholders})
   """

   with connection.cursor() as cursor:
      cursor.execute(query, list(nearby_cities.keys()))
      restaurants = cursor.fetchall()

   for restaurant in restaurants:
      city_id = restaurant["city_id"]
      restaurant["location_distance"] = nearby_cities[city_id]

   return restaurants

def rank_restaurants(restaurants, cuisine_id, min_rating, max_price, hierarchy):
   results = []

   for restaurant in restaurants:
      scores = []
      reasons = []

      # Location
      location_dist = restaurant["location_distance"]

      scores.append(get_closeness(location_dist, MAX_LOCATION_DISTANCE))

      if location_dist > 0:
         reasons.append("Nearby city")

      # Cuisine
      cuisine_dist = get_cuisine_distance(
         cuisine_id,
         restaurant["cuisine_id"],
         hierarchy
      )

      # Penalize general cuisine recomendation
      if restaurant["cuisine_id"] == 7 and cuisine_id != 7: 
         cuisine_dist = max(cuisine_dist, 2)

      if cuisine_dist > MAX_CUISINE_DISTANCE:
         continue

      scores.append(get_closeness(cuisine_dist, MAX_CUISINE_DISTANCE))

      if cuisine_dist > 0:
         reasons.append("Similar cuisine")

      # Rating
      rating = restaurant["rating"]

      if rating is None:
         continue

      rating_dist = 0

      if rating < min_rating:
         rating_dist = rating_distance(min_rating, rating)

      if rating_dist > MAX_RATING_DISTANCE:
         continue

      scores.append(get_closeness(rating_dist, MAX_RATING_DISTANCE))

      if rating_dist > 0:
         reasons.append("Below requested rating")

      # Price
      if max_price is not None:
         price = restaurant["price"]

         if price not in PRICE_VALUES:
            continue

         price_dist = 0

         if PRICE_VALUES[price] > max_price:
            price_dist = price_distance(max_price, price)

         if price_dist > MAX_PRICE_DISTANCE:
            continue

         scores.append(get_closeness(price_dist, MAX_PRICE_DISTANCE))

         if price_dist > 0:
            reasons.append("Above requested price")

      # Calculate overall closeness
      restaurant["closeness"] = get_tuple_closeness(scores)
      restaurant["exact"] = False
      restaurant["reasons"] = reasons

      if len(reasons) > 0:
         results.append(restaurant)

   results.sort(key=itemgetter("closeness"), reverse=True)

   return results[:15]







