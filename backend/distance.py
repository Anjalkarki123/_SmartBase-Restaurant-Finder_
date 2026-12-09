import math

PRICE_VALUES = {
   "Low": 1,
   "Moderate": 2,
   "High": 3
}

CUISINE_ALIASES = {
   326:16, # Burgers to Burger
   186:16  # Hamburger to Burger
}

def price_distance(target, actual):
   return abs(target - PRICE_VALUES[actual])

def rating_distance(target, actual):
   return abs(target - actual)

def get_location_distance(lat1, lon1, lat2, lon2):
   earth_radius = 3958.8

   lat1 = math.radians(lat1)
   lon1 = math.radians(lon1)
   lat2 = math.radians(lat2)
   lon2 = math.radians(lon2)

   delta_lat = lat2 - lat1
   delta_lon = lon2 - lon1

   a = math.sin(delta_lat / 2) ** 2
   a += math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2

   a = min(1.0, max(0.0, a))

   c = 2 * math.asin(math.sqrt(a))

   return earth_radius * c

def load_cuisine_hierarchy(connection):
   hierarchy = {}

   with connection.cursor() as cursor:
      cursor.execute("""
         SELECT cuisine_id, parent_id
         FROM cuisine
      """)

      rows = cursor.fetchall()

   for row in rows:
      hierarchy[row["cuisine_id"]] = row["parent_id"]

   return hierarchy


# Cuisine graph traversal
def get_cuisine_parents(cuisine_id, hierarchy):
   parents = {}
   distance = 0
   current = cuisine_id

   while current != 0:
      parents[current] = distance
      current = hierarchy[current]
      distance += 1

   parents[0] = distance
   return parents

def get_cuisine_distance(target, actual, hierarchy):
   target = CUISINE_ALIASES.get(target, target)
   actual = CUISINE_ALIASES.get(actual, actual)

   target_parents = get_cuisine_parents(target, hierarchy)
   actual_parents = get_cuisine_parents(actual, hierarchy)

   for parent in target_parents:
      if parent in actual_parents:
         return target_parents[parent] + actual_parents[parent]

def get_closeness(distance, max_distance):
   if distance == 0:
      return 1.0

   if distance > max_distance:
      return 0.0

   return 1.0 - (distance / max_distance)

def get_tuple_closeness(scores):
   result = 1.0

   for score in scores:
      result *= score

   return result

