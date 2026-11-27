from geopy.geocoders import Nominatim

geolocator = Nominatim(
    user_agent="SecureWatchAI"
)


def reverse_geocode(latitude, longitude):

    try:

        location = geolocator.reverse(
            (latitude, longitude),
            language="en"
        )

        if not location:

            return {}

        address = location.raw.get(
            "address",
            {}
        )

        return {

            "city":
                address.get("city")
                or address.get("town")
                or address.get("municipality")
                or address.get("village"),


            "district":
                address.get("county"),

            "state":
                address.get("state"),

            "country":
                address.get("country"),

            "postcode":
                address.get("postcode")

        }

    except Exception:

        return {}