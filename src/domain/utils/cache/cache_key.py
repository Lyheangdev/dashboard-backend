from src.domain.enums.authorities_enum import EResource


class CacheKey:
    @staticmethod
    def get_user_info_cache_key(code: str) -> str:
        return f"{EResource.LOGIN.value}_{code}"

    @staticmethod
    def get_general_stats_cache_key() -> str:
        return "GENERAL_STATS"

    @staticmethod
    def get_config_output_key() -> str:
        return "CONFIG_OUTPUT"

    @staticmethod
    def get_config_summary_yields_key() -> str:
        return "CONFIG_SUMMARY_YIELDS"

    @staticmethod
    def get_all_processes_key() -> str:
        return "ALL_PROCESSES"

    @staticmethod
    def get_all_lines_process_by_process(*, process_id: int) -> str:
        return f"LINES_PROCESSES_BELONG_TO_PROCESS{process_id}"
