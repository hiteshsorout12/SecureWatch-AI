import asyncio
import threading
from concurrent.futures import TimeoutError as FutureTimeoutError


class WebRTCEngine:

    def __init__(self):

        self.loop = asyncio.new_event_loop()

        self.thread = threading.Thread(

            target=self.run,

            daemon=True

        )

        self.thread.start()

    def run(self):

        asyncio.set_event_loop(self.loop)

        self.loop.run_forever()

    def execute(self, coroutine, timeout=15):

        future = asyncio.run_coroutine_threadsafe(

            coroutine,

            self.loop

        )

        try:

            return future.result(timeout=timeout)

        except FutureTimeoutError:

            # Don't leave the coroutine running forever in the background;
            # ask it to cancel, then surface a clear error to the caller
            # instead of hanging the Flask worker thread indefinitely.
            future.cancel()

            raise TimeoutError(
                f"WebRTC operation timed out after {timeout}s"
            )


engine = WebRTCEngine()