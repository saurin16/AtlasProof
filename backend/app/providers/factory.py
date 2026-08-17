from app.core.config import get_settings
from app.providers.demo import DeterministicDemoProvider
from app.providers.nvidia import NvidiaProvider, UnavailableProvider


def get_provider(is_demo_case: bool = False):
    settings = get_settings()
    if settings.demo_mode or is_demo_case:
        return DeterministicDemoProvider()
    if settings.nvidia_api_key:
        return NvidiaProvider(settings)
    return UnavailableProvider()

