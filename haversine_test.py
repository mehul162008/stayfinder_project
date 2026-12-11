from listings.utils import haversine

distance = haversine(23.0225, 72.5714, 22.3072, 73.1812)

print("Ahmedabad to Vadodara:", distance, "km")

same_point = haversine(23.0225, 72.5714, 23.0225, 72.5714)

print("Same point:", same_point, "km")

assert 95 <= distance <= 115
assert same_point == 0

print("All tests passed!")