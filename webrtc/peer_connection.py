import asyncio
import uuid

import av

from aiortc import (
    RTCPeerConnection,
    RTCSessionDescription,
    RTCConfiguration,
    RTCIceServer,
    RTCIceCandidate
)
from aiortc.sdp import candidate_from_sdp

from .audio_track import LaptopAudioTrack
from .session_manager import session_manager
from .ice_config import get_ice_servers
from camera.speaker import speaker

RTC_CONFIG = RTCConfiguration(
    iceServers=[
        RTCIceServer(
            urls=server["urls"],
            username=server.get("username"),
            credential=server.get("credential")
        )
        for server in get_ice_servers()
    ]
)


class PeerManager:

    def __init__(self):
        pass

    async def create_peer(self):

        session_id = str(uuid.uuid4())

        pc = RTCPeerConnection(RTC_CONFIG)

        mic = LaptopAudioTrack()
        pc.addTrack(mic)
        session_manager.add(
            session_id,
            pc,
            mic
        )

        @pc.on("track")
        async def on_track(track):

            print("=" * 60)
            print("TRACK RECEIVED")
            print("=" * 60)
            print("Kind:", track.kind)
            print("ID:", track.id)

            if track.kind != "audio":
                return

            print("Receiving Phone Audio...")

            # The phone/browser's Opus track can arrive at whatever
            # sample rate/layout the encoder negotiated. The speaker
            # output stream is opened once, up front, at a fixed
            # rate/layout (see camera/speaker.py), so anything that
            # doesn't already match would previously come out garbled,
            # too fast/slow, or silent. Resampling here guarantees the
            # bytes handed to the speaker always match what it expects,
            # regardless of what the remote side actually sent.
            resampler = av.AudioResampler(
                format="s16",
                layout="mono" if speaker.channels == 1 else "stereo",
                rate=speaker.sample_rate
            )

            loop = asyncio.get_event_loop()

            while True:

                try:

                    frame = await track.recv()

                except Exception as e:

                    print("Track End:", e)

                    break

                try:

                    resampled_frames = resampler.resample(frame)

                except Exception as e:

                    print("Resample Error:", e)

                    continue

                for resampled in resampled_frames:

                    audio_bytes = resampled.to_ndarray().tobytes()

                    # speaker.write() can synchronously open the output
                    # audio device on first use (sounddevice.RawOutputStream
                    # construction + start()), which is a blocking call.
                    # This whole server runs every WebRTC session on one
                    # shared asyncio event loop (see webrtc/engine.py), so
                    # any blocking call made directly here would stall
                    # ICE/signaling for every other session too. Running it
                    # in the default executor keeps that blocking work off
                    # the shared loop.
                    await loop.run_in_executor(
                        None,
                        speaker.write,
                        audio_bytes
                    )

        @pc.on("connectionstatechange")
        async def state():
            print(f"🟢 WebRTC State : {pc.connectionState}")

            if pc.connectionState == "connected":
                session_manager.set_connected(session_id, True)
                return

            if pc.connectionState in (
                "failed",
                "closed",
                "disconnected"
            ):
                session_manager.set_connected(session_id, False)

                # NOTE: `speaker` is a single process-wide instance. Stopping
                # it here assumes only one call is ever active at a time
                # (one camera <-> one viewer), which matches how sessions
                # are created today. If this ever needs to support more than
                # one concurrent session, this needs to become a per-session
                # audio sink instead of a shared global Speaker.
                speaker.stop()

                await session_manager.remove(
                    session_id
                )

        return session_id, pc

    async def create_offer(self):

        session_id, pc = await self.create_peer()

        offer = await pc.createOffer()

        await pc.setLocalDescription(offer)
        print("✅ Local Offer Created")

        return {

            "session": session_id,

            "type": pc.localDescription.type,

            "sdp": pc.localDescription.sdp

        }

    async def receive_answer(self, data):

        session_id = data.get("session")

        if not session_id:
            print("❌ receive_answer called without a session id")
            return

        session_data = session_manager.get(session_id)
        if session_data is None:
            return
        pc = session_data["peer"]

        answer = RTCSessionDescription(
            sdp=data["sdp"],
            type=data["type"]
        )

        await pc.setRemoteDescription(answer)
        print("✅ Remote Description Set")

        # Now that the remote description is applied, flush any ICE
        # candidates that arrived early for this session (browsers commonly
        # start trickling candidates while the /webrtc/answer POST is still
        # in flight, and aiortc requires setRemoteDescription() to have
        # already run before addIceCandidate() will work).
        await self._flush_pending_candidates(session_id, pc)

    # ==========================================
    # Receive ICE Candidate
    # ==========================================

    def _build_ice_candidate(self, candidate_data):
        """Convert a browser RTCIceCandidateInit dict into an aiortc
        RTCIceCandidate."""

        candidate_str = candidate_data.get("candidate")

        if not candidate_str:
            return None

        # Browsers send the full attribute line, e.g.
        # "candidate:842163049 1 udp 1677729535 10.0.0.5 54321 typ host ..."
        # aiortc's candidate_from_sdp expects the part *after* the
        # "candidate:" prefix.
        sdp_fragment = candidate_str

        if sdp_fragment.startswith("candidate:"):
            sdp_fragment = sdp_fragment.split(":", 1)[1]

        ice_candidate = candidate_from_sdp(sdp_fragment)
        ice_candidate.sdpMid = candidate_data.get("sdpMid")
        ice_candidate.sdpMLineIndex = candidate_data.get("sdpMLineIndex")

        return ice_candidate

    async def _flush_pending_candidates(self, session_id, pc):

        pending = session_manager.get_candidates(session_id)

        if not pending:
            return

        print(f"🧊 Flushing {len(pending)} buffered ICE candidate(s)")

        for ice_candidate in list(pending):
            try:
                await pc.addIceCandidate(ice_candidate)
            except Exception as e:
                print("❌ Failed To Add Buffered ICE Candidate:", e)

        pending.clear()

    async def add_candidate(self, data):

        session_id = data.get("session")

        if not session_id:
            print("❌ add_candidate called without a session id")
            return

        session_data = session_manager.get(session_id)

        if session_data is None:

            print("❌ Session Not Found")

            return

        candidate_data = data.get("candidate")

        if not candidate_data:

            print("❌ No Candidate Received")

            return

        pc = session_data["peer"]

        try:
            ice_candidate = self._build_ice_candidate(candidate_data)
        except Exception as e:
            print("❌ Failed To Parse ICE Candidate:", e)
            return

        if ice_candidate is None:
            return

        if pc.remoteDescription is None:
            # Buffer on the session itself (via session_manager) until
            # receive_answer() sets the remote description.
            session_manager.add_candidate(session_id, ice_candidate)
            print("⏳ Buffered ICE Candidate (remote description not set yet)")
            return

        try:
            await pc.addIceCandidate(ice_candidate)
            print("✅ ICE Candidate Added")
        except Exception as e:
            print("❌ Failed To Add ICE Candidate:", e)

    # ==========================================
    # Close Session
    # ==========================================

    async def close(self, session_id):

        session_data = session_manager.get(session_id)

        if session_data is None:

            return

        pc = session_data["peer"]

        mic = session_data.get("microphone")

        try:

            await mic.stop()

        except Exception:

            pass

        try:

            await pc.close()

        except Exception:

            pass

        # See the note in the connectionstatechange handler above about
        # `speaker` being a single shared instance.
        speaker.stop()

        await session_manager.remove(session_id)

        print(f"✅ Session {session_id} Closed")


peer_manager = PeerManager()