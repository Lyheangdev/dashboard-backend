from enum import StrEnum


class BasePubSubWildcardKey(StrEnum):
    USER = "USER_*"
    LINE = "LINE_*"


class PubSubKey(StrEnum):
    USER_UPDATE_ROLE = "USER_UPDATE_ROLE"
    USER_DELETE_ROLE = "USER_DELETE_ROLE"