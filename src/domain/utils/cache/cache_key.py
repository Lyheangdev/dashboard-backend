from src.domain.enums.authorities_enum import EResource


class CacheKey:
    @staticmethod
    def get_user_info_cache_key(email: str) -> str:
        return f"{EResource.LOGIN.value}_{email}"
