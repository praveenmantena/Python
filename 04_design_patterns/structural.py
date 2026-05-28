"""
structural.py — Structural design patterns in Python.

Patterns covered:
1. Adapter  — class adapter and object adapter
2. Decorator — class-based (distinct from Python's @decorator syntax)
3. Facade   — simplified interface over a complex subsystem
4. Proxy    — lazy loading, caching, and access-control proxies
5. Composite — tree of components treated uniformly
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from typing import Any


# =========================================================================== #
#  1. Adapter                                                                  #
# =========================================================================== #

# --- Existing incompatible interface ---
class LegacyPaymentGateway:
    """Old third-party API with a different method signature."""

    def make_payment(self, amount_cents: int, currency_code: str, card_number: str) -> dict:
        print(f"  [Legacy] Processing {amount_cents} {currency_code} on card ...{card_number[-4:]}")
        return {"legacy_transaction_id": "TXN-001", "status": "approved"}

    def refund_payment(self, transaction_id: str, amount_cents: int) -> dict:
        print(f"  [Legacy] Refunding {amount_cents} for {transaction_id}")
        return {"refund_id": "REF-001", "status": "refunded"}


class CryptoPaymentAPI:
    """Another third-party API (completely different interface)."""

    def send_crypto(self, wallet_address: str, amount_satoshi: int, coin: str) -> str:
        print(f"  [Crypto] Sending {amount_satoshi} {coin} to {wallet_address[:8]}...")
        return "crypto_tx_0xABCD"


# --- Target interface our application expects ---
class PaymentProcessor(ABC):
    @abstractmethod
    def charge(self, amount_usd: float, card_token: str) -> str:
        """Charge `amount_usd` USD using `card_token`. Returns transaction ID."""

    @abstractmethod
    def refund(self, transaction_id: str, amount_usd: float) -> bool:
        """Refund a previous transaction. Returns True on success."""


# --- Object Adapter: wraps the incompatible object ---
class LegacyPaymentAdapter(PaymentProcessor):
    """
    Object adapter: holds a reference to the adaptee and delegates to it,
    translating arguments and return values along the way.
    """

    def __init__(self, gateway: LegacyPaymentGateway) -> None:
        self._gateway = gateway

    def charge(self, amount_usd: float, card_token: str) -> str:
        amount_cents = int(amount_usd * 100)
        result = self._gateway.make_payment(amount_cents, "USD", card_token)
        return result["legacy_transaction_id"]

    def refund(self, transaction_id: str, amount_usd: float) -> bool:
        amount_cents = int(amount_usd * 100)
        result = self._gateway.refund_payment(transaction_id, amount_cents)
        return result["status"] == "refunded"


class CryptoAdapter(PaymentProcessor):
    """Adapts CryptoPaymentAPI to the PaymentProcessor interface."""
    USD_TO_SATOSHI = 1_000_000   # simplified

    def __init__(self, api: CryptoPaymentAPI, wallet: str) -> None:
        self._api = api
        self._wallet = wallet

    def charge(self, amount_usd: float, card_token: str) -> str:
        satoshi = int(amount_usd * self.USD_TO_SATOSHI)
        return self._api.send_crypto(self._wallet, satoshi, "BTC")

    def refund(self, transaction_id: str, amount_usd: float) -> bool:
        print(f"  [Crypto] Refund not supported for {transaction_id}")
        return False


def process_payment(processor: PaymentProcessor, amount: float, token: str) -> None:
    """Client code — only knows about PaymentProcessor."""
    tx_id = processor.charge(amount, token)
    print(f"  Transaction: {tx_id}")
    success = processor.refund(tx_id, amount / 2)
    print(f"  Partial refund: {'ok' if success else 'failed'}")


def demo_adapter() -> None:
    print("\n--- Adapter ---")

    processors: list[PaymentProcessor] = [
        LegacyPaymentAdapter(LegacyPaymentGateway()),
        CryptoAdapter(CryptoPaymentAPI(), "1A2B3C4D5E6F7G8H"),
    ]
    for processor in processors:
        process_payment(processor, 49.99, "tok_visa_4242")
        print()


# =========================================================================== #
#  2. Decorator (class-based, structural GoF pattern)                         #
# =========================================================================== #

class TextComponent(ABC):
    """Component interface."""

    @abstractmethod
    def render(self) -> str: ...

    @abstractmethod
    def get_cost(self) -> float: ...


class PlainText(TextComponent):
    """Concrete component."""

    def __init__(self, text: str) -> None:
        self._text = text

    def render(self) -> str:
        return self._text

    def get_cost(self) -> float:
        return 0.0


class TextDecorator(TextComponent):
    """Base decorator: wraps a TextComponent and delegates to it."""

    def __init__(self, component: TextComponent) -> None:
        self._component = component

    def render(self) -> str:
        return self._component.render()

    def get_cost(self) -> float:
        return self._component.get_cost()


class BoldDecorator(TextDecorator):
    def render(self) -> str:
        return f"<b>{super().render()}</b>"

    def get_cost(self) -> float:
        return super().get_cost() + 0.1


class ItalicDecorator(TextDecorator):
    def render(self) -> str:
        return f"<i>{super().render()}</i>"

    def get_cost(self) -> float:
        return super().get_cost() + 0.1


class UnderlineDecorator(TextDecorator):
    def render(self) -> str:
        return f"<u>{super().render()}</u>"

    def get_cost(self) -> float:
        return super().get_cost() + 0.05


class TruncateDecorator(TextDecorator):
    """Decorator that adds behaviour (truncation) rather than wrapping."""

    def __init__(self, component: TextComponent, max_len: int) -> None:
        super().__init__(component)
        self._max_len = max_len

    def render(self) -> str:
        text = super().render()
        if len(text) > self._max_len:
            return text[: self._max_len] + "…"
        return text


def demo_decorator() -> None:
    print("\n--- Decorator (class-based) ---")

    base = PlainText("Hello, World!")
    print(f"  Plain:             {base.render()}")

    bold = BoldDecorator(base)
    print(f"  Bold:              {bold.render()}")

    bold_italic = ItalicDecorator(BoldDecorator(base))
    print(f"  Bold+Italic:       {bold_italic.render()}")

    all_three = UnderlineDecorator(ItalicDecorator(BoldDecorator(base)))
    print(f"  Bold+Italic+Under: {all_three.render()}")
    print(f"  Cost:              {all_three.get_cost():.2f}")

    truncated = TruncateDecorator(BoldDecorator(PlainText("A very long title here")), 10)
    print(f"  Truncated bold:    {truncated.render()}")


# =========================================================================== #
#  3. Facade                                                                   #
# =========================================================================== #

# Complex subsystems
class AudioDecoder:
    def decode(self, file: str) -> bytes:
        print(f"  [AudioDecoder] Decoding {file}")
        return b"raw_audio_data"


class VideoDecoder:
    def decode(self, file: str) -> bytes:
        print(f"  [VideoDecoder] Decoding {file}")
        return b"raw_video_data"


class AudioMixer:
    def mix(self, audio: bytes, volume: float) -> bytes:
        print(f"  [AudioMixer] Mixing audio at volume {volume}")
        return audio


class VideoRenderer:
    def render(self, video: bytes, resolution: str) -> bytes:
        print(f"  [VideoRenderer] Rendering at {resolution}")
        return video


class SubtitleParser:
    def parse(self, subtitle_file: str) -> list[str]:
        print(f"  [SubtitleParser] Parsing {subtitle_file}")
        return ["00:00:01 Hello", "00:00:03 World"]


class DisplayDriver:
    def show(self, frame: bytes) -> None:
        print(f"  [DisplayDriver] Showing frame ({len(frame)} bytes)")

    def close(self) -> None:
        print("  [DisplayDriver] Closing display")


class MediaPlayerFacade:
    """
    Facade: provides a simple play() interface that orchestrates
    all the complex subsystems internally.
    """

    def __init__(self) -> None:
        self._audio_dec  = AudioDecoder()
        self._video_dec  = VideoDecoder()
        self._mixer      = AudioMixer()
        self._renderer   = VideoRenderer()
        self._subtitles  = SubtitleParser()
        self._display    = DisplayDriver()

    def play(
        self,
        video_file: str,
        subtitle_file: str | None = None,
        volume: float = 0.8,
        resolution: str = "1080p",
    ) -> None:
        print(f"  Playing {video_file!r}:")
        audio  = self._audio_dec.decode(video_file)
        video  = self._video_dec.decode(video_file)
        mixed  = self._mixer.mix(audio, volume)
        frame  = self._renderer.render(video, resolution)
        if subtitle_file:
            subs = self._subtitles.parse(subtitle_file)
            print(f"  Loaded {len(subs)} subtitle lines")
        self._display.show(frame)

    def stop(self) -> None:
        self._display.close()


def demo_facade() -> None:
    print("\n--- Facade ---")
    player = MediaPlayerFacade()
    player.play("movie.mp4", subtitle_file="movie.srt", volume=0.9)
    player.stop()


# =========================================================================== #
#  4. Proxy                                                                    #
# =========================================================================== #

class DataService(ABC):
    @abstractmethod
    def fetch(self, key: str) -> dict: ...


class RealDataService(DataService):
    """Expensive service: slow to initialise, slow per request."""

    def __init__(self) -> None:
        print("  [RealDataService] Initialising (expensive!)")
        time.sleep(0.05)

    def fetch(self, key: str) -> dict:
        print(f"  [RealDataService] Fetching {key!r} from DB")
        time.sleep(0.02)
        return {"key": key, "value": f"data_for_{key}"}


class LazyProxy(DataService):
    """
    Virtual (lazy-loading) proxy: defers creation of the expensive object
    until it is actually needed.
    """

    def __init__(self) -> None:
        self._real_service: RealDataService | None = None

    def _ensure_initialised(self) -> RealDataService:
        if self._real_service is None:
            self._real_service = RealDataService()
        return self._real_service

    def fetch(self, key: str) -> dict:
        return self._ensure_initialised().fetch(key)


class CachingProxy(DataService):
    """
    Caching proxy: wraps a real service and caches results.
    Subsequent calls with the same key return instantly.
    """

    def __init__(self, real: DataService) -> None:
        self._real = real
        self._cache: dict[str, dict] = {}
        self.hits = 0
        self.misses = 0

    def fetch(self, key: str) -> dict:
        if key in self._cache:
            self.hits += 1
            print(f"  [CachingProxy] Cache HIT for {key!r}")
            return self._cache[key]
        self.misses += 1
        result = self._real.fetch(key)
        self._cache[key] = result
        return result


class AccessControlProxy(DataService):
    """
    Protection proxy: checks authorisation before forwarding the request.
    """

    def __init__(self, real: DataService, allowed_keys: set[str]) -> None:
        self._real = real
        self._allowed = allowed_keys

    def fetch(self, key: str) -> dict:
        if key not in self._allowed:
            raise PermissionError(f"Access denied for key {key!r}")
        return self._real.fetch(key)


def demo_proxy() -> None:
    print("\n--- Proxy ---")

    print("  Lazy proxy (real service not yet created):")
    proxy = LazyProxy()
    print("  First fetch (triggers init):")
    proxy.fetch("user:1")
    print("  Second fetch (already init):")
    proxy.fetch("user:2")

    print()
    print("  Caching proxy:")
    real = RealDataService()
    cached = CachingProxy(real)
    cached.fetch("config:timeout")
    cached.fetch("config:timeout")   # cache hit
    cached.fetch("config:host")
    print(f"  Cache stats: hits={cached.hits}, misses={cached.misses}")

    print()
    print("  Access-control proxy:")
    acl = AccessControlProxy(real, allowed_keys={"public:info", "public:faq"})
    acl.fetch("public:info")
    try:
        acl.fetch("private:secrets")
    except PermissionError as e:
        print(f"  Caught: {e}")


# =========================================================================== #
#  5. Composite                                                                #
# =========================================================================== #

class FileSystemComponent(ABC):
    """Component: common interface for files and directories."""

    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def size(self) -> int: ...

    @abstractmethod
    def display(self, indent: int = 0) -> None: ...

    @abstractmethod
    def count_files(self) -> int: ...


class File(FileSystemComponent):
    """Leaf node."""

    def __init__(self, name: str, size_bytes: int) -> None:
        super().__init__(name)
        self._size = size_bytes

    def size(self) -> int:
        return self._size

    def display(self, indent: int = 0) -> None:
        print(f"{'  ' * indent}📄 {self.name} ({self._size:,} bytes)")

    def count_files(self) -> int:
        return 1


class Directory(FileSystemComponent):
    """Composite node: can contain Files and other Directories."""

    def __init__(self, name: str) -> None:
        super().__init__(name)
        self._children: list[FileSystemComponent] = []

    def add(self, component: FileSystemComponent) -> "Directory":
        self._children.append(component)
        return self

    def remove(self, name: str) -> None:
        self._children = [c for c in self._children if c.name != name]

    def size(self) -> int:
        return sum(c.size() for c in self._children)

    def display(self, indent: int = 0) -> None:
        print(f"{'  ' * indent}📁 {self.name}/ ({self.size():,} bytes)")
        for child in self._children:
            child.display(indent + 1)

    def count_files(self) -> int:
        return sum(c.count_files() for c in self._children)


def demo_composite() -> None:
    print("\n--- Composite ---")

    # Build a filesystem tree
    root = Directory("project")
    src = Directory("src")
    tests = Directory("tests")
    docs = Directory("docs")

    src.add(File("main.py", 2048)).add(File("utils.py", 1024)).add(File("models.py", 4096))
    tests.add(File("test_main.py", 1536)).add(File("test_utils.py", 768))
    docs.add(File("README.md", 512)).add(File("API.md", 3072))

    (root
        .add(src)
        .add(tests)
        .add(docs)
        .add(File("requirements.txt", 256))
        .add(File(".gitignore", 128)))

    root.display()
    print(f"\n  Total size: {root.size():,} bytes")
    print(f"  Total files: {root.count_files()}")
    print(f"  src/ size: {src.size():,} bytes")
    print(f"  tests/ file count: {tests.count_files()}")


# =========================================================================== #
#  Entry point                                                                  #
# =========================================================================== #

if __name__ == "__main__":
    print("=" * 55)
    print("Structural Patterns Demo")
    print("=" * 55)

    demo_adapter()
    demo_decorator()
    demo_facade()
    demo_proxy()
    demo_composite()
