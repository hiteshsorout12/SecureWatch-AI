import asyncio
from datetime import datetime

from winsdk.windows.devices.geolocation import (
    Geolocator,
    PositionAccuracy
)


async def get_windows_location():

    try:

        locator = Geolocator()

        # Prefer high accuracy
        locator.desired_accuracy = (
            PositionAccuracy.HIGH
        )

        position = await locator.get_geoposition_async()

        coordinate = position.coordinate
        point = coordinate.point.position

        latitude = point.latitude
        longitude = point.longitude

        accuracy = None

        try:

            accuracy = coordinate.accuracy_in_meters

        except Exception:

            pass

        return {

            "success": True,

            "provider": "Windows Location",

            "latitude": latitude,

            "longitude": longitude,

            "accuracy": accuracy,

            "timestamp": datetime.utcnow().isoformat()

        }

    except Exception as e:

        return {

            "success": False,

            "provider": "Windows Location",

            "latitude": None,

            "longitude": None,

            "accuracy": None,

            "timestamp": datetime.utcnow().isoformat(),

            "error": str(e)

        }


def get_location():

    return asyncio.run(
        get_windows_location()
    )


if __name__ == "__main__":

    result = get_location()

    print("=" * 60)
    print("SecureWatch Windows Location")
    print("=" * 60)

    if result["success"]:

        print("Provider :", result["provider"])
        print("Latitude :", result["latitude"])
        print("Longitude:", result["longitude"])
        print("Accuracy :", result["accuracy"])
        print("Timestamp:", result["timestamp"])

    else:

        print("Location Error")
        print(result["error"])