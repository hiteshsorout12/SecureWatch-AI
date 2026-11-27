from .peer_connection import peer_manager


# ---------------------------------------
# Create Offer
# ---------------------------------------

async def create_offer():

    print("📡 Creating WebRTC Offer")

    return await peer_manager.create_offer()


# ---------------------------------------
# Receive Answer
# ---------------------------------------

async def receive_answer(data):

    print("📥 Received WebRTC Answer")

    session_id = data.get("session")

    if not session_id or not data.get("sdp") or not data.get("type"):

        return {

            "success": False,

            "message": "Missing session, sdp, or type"

        }

    await peer_manager.receive_answer(data)

    return {

        "success": True

    }


# ---------------------------------------
# Receive ICE Candidate
# ---------------------------------------

async def add_candidate(data):

    print("🧊 ICE Candidate Received")

    session_id = data.get("session")
    candidate = data.get("candidate")

    if not session_id or not candidate:

        return {

            "success": False,

            "message": "Missing session or candidate"

        }

    await peer_manager.add_candidate(data)

    return {

        "success": True

    }


# ---------------------------------------
# Close Connection
# ---------------------------------------

async def close_peer(data):

    print("🔴 Closing WebRTC Session")

    session_id = data.get("session")

    if not session_id:

        return {

            "success": False,

            "message": "Missing session"

        }

    await peer_manager.close(session_id)

    return {

        "success": True

    }