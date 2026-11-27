import asyncio
import fractions
import numpy as np
import av
import sounddevice as sd

from aiortc import MediaStreamTrack


class LaptopAudioTrack(MediaStreamTrack):

    kind = "audio"

    def __init__(self):

        super().__init__()

        self.sample_rate = 48000

        self.channels = 1

        self.blocksize = 960

        self.loop = asyncio.get_event_loop()

        self.queue = asyncio.Queue(maxsize=10)

        self._timestamp = 0

        self.stream = sd.InputStream(

            samplerate=self.sample_rate,

            channels=self.channels,

            dtype="int16",

            blocksize=self.blocksize,

            callback=self.callback

        )

        self.stream.start()

    def callback(
        self,
        indata,
        frames,
        time,
        status
    ):

        if status:
            print(status)

        try:

            self.loop.call_soon_threadsafe(

                self.safe_put,

                indata.copy()

            )

        except RuntimeError:

            pass

    async def recv(self):

        samples = await self.queue.get()

        # sounddevice hands us `samples` shaped (blocksize, channels) -- e.g.
        # (960, 1) for mono. PyAV's from_ndarray() for a packed format like
        # "s16" instead expects a single interleaved row: (1, samples *
        # channels). Passing the raw sounddevice shape straight through
        # raised a ValueError on every single call (960 != 1), which
        # aiortc's RTCRtpSender silently caught and used as its signal to
        # stop sending on this track entirely after the very first frame --
        # no audio ever went out, with no visible crash, because the RTCP
        # heartbeat keeps running independently of whether recv() succeeds.
        # reshape(1, -1) flattens it into the interleaved row PyAV wants
        # without changing the underlying sample order (numpy's default
        # reshape is row-major, matching how sounddevice already lays the
        # bytes out for a single channel).
        samples = samples.reshape(1, -1)

        frame = av.AudioFrame.from_ndarray(

            samples,

            format="s16",

            layout="mono"

        )

        frame.sample_rate = self.sample_rate

        frame.time_base = fractions.Fraction(

            1,

            self.sample_rate

        )

        # Not strictly required by aiortc's Opus encoder (it derives its own
        # RTP timestamps from the encoded packet stream, not from this
        # value), but keeping it correct avoids surprises anywhere else in
        # the pipeline that might read frame.pts directly.
        frame.pts = self._timestamp
        self._timestamp += frame.samples

        return frame

    def stop(self):

        if self.stream:

            self.stream.stop()

            self.stream.close()

            self.stream = None

        while not self.queue.empty():

            try:

                self.queue.get_nowait()

            except:

                break

        super().stop()

    def safe_put(self, data):

        if self.queue.full():

            try:
                self.queue.get_nowait()
            except asyncio.QueueEmpty:
                pass

        try:
            self.queue.put_nowait(data)
        except asyncio.QueueFull:
            pass