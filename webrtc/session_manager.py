class SessionManager:

    def __init__(self):

        self.sessions = {}

    # ------------------------------------
    # Create Session
    # ------------------------------------

    def add(self, session_id, peer, microphone=None):

        self.sessions[session_id] = {

            "peer": peer,

            "microphone": microphone,

            "candidates": [],

            "connected": False

        }

    # ------------------------------------
    # Get Full Session
    # ------------------------------------

    def get(self, session_id):

        return self.sessions.get(session_id)

    # ------------------------------------
    # Get Peer Only
    # ------------------------------------

    def get_peer(self, session_id):

        session_data = self.get(session_id)

        if session_data:

            return session_data["peer"]

        return None

    # ------------------------------------
    # Get Microphone
    # ------------------------------------

    def get_microphone(self, session_id):

        session_data = self.get(session_id)

        if session_data:

            return session_data["microphone"]

        return None

    # ------------------------------------
    # Store ICE Candidate
    # ------------------------------------

    def add_candidate(self, session_id, candidate):

        session_data = self.get(session_id)

        if session_data:

            session_data["candidates"].append(candidate)

    # ------------------------------------
    # Get Candidates
    #
    # NOTE: returns the live list stored on the session, not a copy, so
    # callers that fully drain it (e.g. after applying buffered ICE
    # candidates) can call .clear() on the result to reset it in place.
    # ------------------------------------

    def get_candidates(self, session_id):

        session_data = self.get(session_id)

        if session_data:

            return session_data["candidates"]

        return []

    # ------------------------------------
    # Connection State
    # ------------------------------------

    def set_connected(self, session_id, state):

        session_data = self.get(session_id)

        if session_data:

            session_data["connected"] = state

    # ------------------------------------
    # Is Connected
    # ------------------------------------

    def is_connected(self, session_id):

        session_data = self.get(session_id)

        if session_data:

            return session_data["connected"]

        return False

    # ------------------------------------
    # Remove Session
    # ------------------------------------

    async def remove(self, session_id):

        session_data = self.sessions.pop(

            session_id,

            None

        )

        if not session_data:

            return

        mic = session_data.get("microphone")

        if mic:

            try:

                await mic.stop()

            except Exception:

                pass

        peer = session_data.get("peer")

        if peer:

            try:

                await peer.close()

            except Exception:

                pass

    # ------------------------------------
    # Clear All
    # ------------------------------------

    async def clear(self):

        for session_id in list(self.sessions.keys()):

            await self.remove(session_id)


session_manager = SessionManager()