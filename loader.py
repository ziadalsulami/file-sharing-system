
from itertools import cycle
from shutil import get_terminal_size
from threading import Thread
from time import sleep


class Loader:

    def __init__(self, desc="Loading...", end="Done!", timeout=0.1):
        self.desc = desc
        self.end = end
        self.timeout = timeout

        self._thread = Thread(target=self._animate, daemon=True)

        self.steps = ["⢿", "⣻", "⣽", "⣾", "⣷", "⣯", "⣟", "⡿"]

        self.done = False

    def start(self):
        self._thread.start()
        return self

    def _animate(self):
        for c in cycle(self.steps):
            if self.done:
                break

            print(f"\r{self.desc} {c}", flush=True, end="")
            sleep(self.timeout)

    def stop(self):
        self.done = True

        # Wait for the animation thread to finish
        self._thread.join()

        cols = get_terminal_size((80, 20)).columns

        print("\r" + " " * cols, end="", flush=True)
        print(f"\r{self.end}", flush=True)
