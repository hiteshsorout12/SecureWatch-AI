from urllib.parse import quote


def generate_map_link(latitude, longitude):

    return (
        f"https://www.google.com/maps?q="
        f"{latitude},{longitude}"
    )


def generate_navigation_link(latitude, longitude):

    return (
        f"https://www.google.com/maps/dir/?api=1"
        f"&destination={latitude},{longitude}"
    )


def generate_place_link(address):

    return (
        "https://www.google.com/maps/search/?api=1"
        f"&query={quote(address)}"
    )


def generate_location_data(location):

    latitude = location.get("latitude")
    longitude = location.get("longitude")

    return {

        "latitude": latitude,

        "longitude": longitude,

        "provider": location.get(
            "provider",
            "Unknown"
        ),

        "accuracy": location.get("accuracy"),

        "timestamp": location.get("timestamp"),

        "map_url": generate_map_link(
            latitude,
            longitude
        ),

        "navigation_url": generate_navigation_link(
            latitude,
            longitude
        )

    }