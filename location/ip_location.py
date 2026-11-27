import requests

API_URL = "http://ip-api.com/json/"


def get_location():

    try:

        response = requests.get(

            API_URL,

            timeout=5

        )

        response.raise_for_status()

        data = response.json()

        if data.get("status") != "success":

            return {

                "success": False,

                "provider": "IP Geolocation",

                "error": data.get(
                    "message",
                    "Unknown Error"
                )

            }

        return {

            "success": True,

            "provider": "IP Geolocation",

            "ip": data.get("query"),

            "latitude": data.get("lat"),

            "longitude": data.get("lon"),

            "city": data.get("city"),

            "district": data.get("district"),

            "state": data.get("regionName"),

            "country": data.get("country"),

            "zip": data.get("zip"),

            "timezone": data.get("timezone"),

            "isp": data.get("isp"),

            "organization": data.get("org"),

            "as": data.get("as"),

            "accuracy": None,

            "source": "Public IP"

        }

    except requests.Timeout:

        return {

            "success": False,

            "provider": "IP Geolocation",

            "error": "Connection Timed Out"

        }

    except requests.ConnectionError:

        return {

            "success": False,

            "provider": "IP Geolocation",

            "error": "No Internet Connection"

        }

    except Exception as e:

        return {

            "success": False,

            "provider": "IP Geolocation",

            "error": str(e)

        }


if __name__ == "__main__":

    result = get_location()

    print("=" * 60)
    print("SecureWatch IP Location")
    print("=" * 60)

    if result["success"]:

        print("IP         :", result["ip"])
        print("Latitude   :", result["latitude"])
        print("Longitude  :", result["longitude"])
        print("City       :", result["city"])
        print("State      :", result["state"])
        print("Country    :", result["country"])
        print("ISP        :", result["isp"])

    else:

        print("Location Error")
        print(result["error"])