import math
import os
import time

from location.windows_location import (
    get_location as get_windows_location
)

from location.ip_location import (
    get_location as get_ip_location
)

from location.reverse_geocoder import (
    reverse_geocode
)

from services.device_status_service import (
    update_device_status
)

from services.location_history_service import (
    save_location_history
)

from services.socket_service import (
    publish_location
)

DEVICE_NAME = "SecureWatch-Laptop"

UPDATE_INTERVAL = 5

MOVEMENT_THRESHOLD_METERS = 10

# Save a history point at least once even if device doesn't move.
# (Recommended for a short live session.)
HISTORY_FIRST_SAVE = True

# Also save a checkpoint on this schedule even with no movement, so a
# stationary laptop (the common case - most laptops don't move for
# hours) doesn't just stop producing history after the first point.
HISTORY_INTERVAL_SECONDS = 300

# Debug prints - set SECUREWATCH_DEBUG_TRACKER=1 in the environment to
# enable without editing source.
DEBUG_TRACKER = os.environ.get("SECUREWATCH_DEBUG_TRACKER") == "1"

_last_latitude = None
_last_longitude = None
_last_history_saved_ts = None
_last_history_saved_once = False



# =====================================================
# Distance
# =====================================================

def distance_meters(lat1, lon1, lat2, lon2):

    R = 6371000

    phi1 = math.radians(float(lat1))
    phi2 = math.radians(float(lat2))

    dphi = math.radians(float(lat2) - float(lat1))
    dlambda = math.radians(float(lon2) - float(lon1))

    a = (

        math.sin(dphi / 2) ** 2 +

        math.cos(phi1) *

        math.cos(phi2) *

        math.sin(dlambda / 2) ** 2

    )

    return (

        2 *

        R *

        math.atan2(

            math.sqrt(a),

            math.sqrt(1 - a)

        )

    )


# =====================================================
# Stability Controls (prevent Windows/IP oscillation)
# =====================================================

WINDOWS_PROVIDER_LOCK_SECONDS = 45

_last_provider = None
_last_windows_success_ts = None


# =====================================================
# Best Location
# =====================================================

def get_best_location():

    global _last_provider, _last_windows_success_ts

    windows = get_windows_location()

    ip = get_ip_location()

    if DEBUG_TRACKER:
        print("=" * 60)
        print("WINDOWS LOCATION:")
        print(windows)
        print("=" * 60)

        print("IP LOCATION:")
        print(ip)
        print("=" * 60)


    now_ts = time.time()

    def _windows_result():
        address = reverse_geocode(
            windows["latitude"],
            windows["longitude"]
        )

        if DEBUG_TRACKER:
            print("REVERSE GEOCODER:")
            print(address)
            print("=" * 60)


        city = address.get("city")
        country = address.get("country")

        # Show physical address location only when it is very likely to be real.
        # If reverse-geocoding returns a city but it doesn't contain meaningful text,
        # blank it so UI won't keep showing a wrong fixed locality.
        if isinstance(city, str) and city.strip():
            city = city.strip()
        else:
            city = ""

        if isinstance(country, str) and country.strip():
            country = country.strip()
        else:
            country = ""

        return {
            "provider": "Windows Location",
            "latitude": windows["latitude"],
            "longitude": windows["longitude"],
            "accuracy": windows.get("accuracy"),
            "city": city,
            "district": address.get("district"),
            "state": address.get("state"),
            "country": country,
            "ip": ip.get("ip"),
            "isp": ip.get("isp"),
        }



    def _ip_result():
        return {
            "provider": "IP Geolocation",
            "latitude": ip.get("latitude"),
            "longitude": ip.get("longitude"),
            "accuracy": None,
            "city": ip.get("city"),
            "district": ip.get("district"),
            "state": ip.get("state"),
            "country": ip.get("country"),
            "ip": ip.get("ip"),
            "isp": ip.get("isp"),
        }

    # If Windows succeeded, use it and lock provider for a short time.
    if windows.get("success") and windows.get("latitude") is not None and windows.get("longitude") is not None:
        _last_provider = "Windows Location"
        _last_windows_success_ts = now_ts
        return _windows_result()

    # If Windows didn't succeed, but we recently had a Windows fix,
    # keep using the last known Windows provider to prevent flipping.
    if (
        _last_provider == "Windows Location"
        and _last_windows_success_ts is not None
        and (now_ts - _last_windows_success_ts) <= WINDOWS_PROVIDER_LOCK_SECONDS
    ):
        # Best effort: if windows returned lat/lon None we can't reconstruct
        # lat/lon/city reliably; fall back to IP but keep provider stable
        # by returning IP-derived city/country while keeping provider label stable.
        # (Prevents UI flip between providers.)
        ip_payload = _ip_result()
        ip_payload["provider"] = "Windows Location"
        return ip_payload

    # Default fallback: IP
    _last_provider = "IP Geolocation"
    return _ip_result()


def _is_valid_coordinate(value):
    try:
        if value is None:
            return False
        return -90.0 <= float(value) <= 90.0 if value == value else False
    except Exception:
        return False



# =====================================================
# Main Loop
# =====================================================

def run():

    global moved

    while True:

        try:

            location = get_best_location()

            # If Windows is very likely correct but reverse-geocode is returning a wrong area,
            # prefer Windows city/country only when coordinates are valid.
            if location.get("provider") == "Windows Location":
                if not _is_valid_coordinate(location.get("latitude")) or not _is_valid_coordinate(location.get("longitude")):
                    location["city"] = ""
                    location["country"] = ""


            # ------------------------------
            # Persist ALL fields from the SAME chosen provider result
            # ------------------------------
            update_device_status(
                device_name=DEVICE_NAME,
                ip_address=location.get("ip"),
                city=location.get("city"),
                country=location.get("country"),
                latitude=location.get("latitude"),
                longitude=location.get("longitude"),
                provider=location.get("provider"),
                accuracy=location.get("accuracy"),
            )

            global _last_latitude, _last_longitude
            global _last_history_saved_ts, _last_history_saved_once

            moved = False

            # Always attempt first history save so UI doesn't start with no history.
            should_save = False
            if HISTORY_FIRST_SAVE and not _last_history_saved_once:
                should_save = True

            # Movement-based save (keeps history meaningful).
            if (
                _last_latitude is None
                or distance_meters(
                    _last_latitude,
                    _last_longitude,
                    location["latitude"],
                    location["longitude"]
                ) >= MOVEMENT_THRESHOLD_METERS
            ):
                moved = True
                should_save = True

            # Time-based fallback save - a stationary device would otherwise
            # never trigger the movement-based condition above again after
            # the first point, silently going dark in the history view.
            if (
                not should_save
                and _last_history_saved_ts is not None
                and (time.time() - _last_history_saved_ts) >= HISTORY_INTERVAL_SECONDS
            ):
                should_save = True

            if should_save and location.get("latitude") is not None and location.get("longitude") is not None:
                save_location_history(
                    DEVICE_NAME,
                    str(location["latitude"]),
                    str(location["longitude"])
                )

                _last_latitude = location["latitude"]
                _last_longitude = location["longitude"]
                _last_history_saved_once = True
                _last_history_saved_ts = time.time()

                if DEBUG_TRACKER:
                    print("📍 Location History Saved")


            # =====================================
            # REAL-TIME SOCKET UPDATE
            # =====================================

            publish_location({
                "device_name": DEVICE_NAME,
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "city": location["city"],
                "district": location["district"],
                "state": location["state"],
                "country": location["country"],
                "provider": location["provider"],
                "accuracy": location["accuracy"],
                "ip": location.get("ip"),
                "moved": moved
            })

            print("=" * 60)
            print("SecureWatch Live Tracker")
            print("=" * 60)
            print("Provider :", location["provider"])
            print("Latitude :", location["latitude"])
            print("Longitude:", location["longitude"])
            print("City     :", location["city"])
            print("Country  :", location["country"])
            print("Moved    :", moved)

        except Exception as e:
            print("Tracker Error:", e)

        time.sleep(UPDATE_INTERVAL)


if __name__ == "__main__":
    run()