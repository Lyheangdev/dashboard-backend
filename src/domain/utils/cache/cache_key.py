from src.domain.enums.authorities_enum import EResource


class CacheKey:
    @staticmethod
    def get_user_info_cache_key(email: str) -> str:
        return f"{EResource.LOGIN.value}_{email}"

    @staticmethod
    def get_general_stats_cache_key() -> str:
        return "GENERAL_STATS"
