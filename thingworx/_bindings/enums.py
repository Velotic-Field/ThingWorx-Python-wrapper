"""
ThingWorx C SDK enumeration definitions.

All enums match the values defined in twDefinitions.h exactly.
"""

from enum import IntEnum


class BaseType(IntEnum):
    """Enumeration of ThingWorx base types (enum BaseType in twDefinitions.h)."""
    NOTHING = -1
    STRING = 0
    NUMBER = 1
    BOOLEAN = 2
    DATETIME = 3
    TIMESPAN = 4
    INFOTABLE = 5
    LOCATION = 6
    XML = 7
    JSON = 8
    QUERY = 9
    IMAGE = 10
    HYPERLINK = 11
    IMAGELINK = 12
    PASSWORD = 13
    HTML = 14
    TEXT = 15
    TAGS = 16
    SCHEDULE = 17
    VARIANT = 18
    GUID = 20
    BLOB = 21
    INTEGER = 22
    LONG = 23
    PROPERTYNAME = 50
    SERVICENAME = 51
    EVENTNAME = 52
    THINGNAME = 100
    THINGSHAPENAME = 101
    THINGTEMPLATENAME = 102
    DATASHAPENAME = 104
    MASHUPNAME = 105
    MENUNAME = 106
    BASETYPENAME = 107
    USERNAME = 108
    GROUPNAME = 109
    CATEGORYNAME = 110
    STATEDEFINITIONNAME = 111
    STYLEDEFINITIONNAME = 112
    MODELTAGVOCABULARYNAME = 113
    DATATAGVOCABULARYNAME = 114
    NETWORKNAME = 115
    MEDIAENTITYNAME = 116
    APPLICATIONKEYNAME = 117
    LOCALIZATIONTABLENAME = 118
    ORGANIZATIONNAME = 119
    DASHBOARDNAME = 120
    UNKNOWN_TYPE = 121


class EntityType(IntEnum):
    """Enumeration of entity types (enum entityTypeEnum in twDefinitions.h)."""
    UNDEFINED = 0x00
    THING = 0x0A
    THINGSHAPES = 0x0B
    THINGTEMPLATES = 0x0C
    THINGPACKAGES = 0x0D
    NETWORKS = 0x0E
    DATASHAPES = 0x0F
    MODELTAGS = 0x14
    DATATAGS = 0x15
    MASHUPS = 0x1E
    WIDGETS = 0x1F
    STYLEDEFINITIONS = 0x20
    STATEDEFINITIONS = 0x21
    MENUS = 0x22
    MEDIAENTITIES = 0x23
    LOCALIZATIONTABLES = 0x24
    DASHBOARDS = 0x27
    LOGS = 0x28
    USERS = 0x32
    GROUPS = 0x33
    ORGANIZATIONS = 0x34
    APPLICATIONKEYS = 0x35
    DIRECTORYSERVICES = 0x36
    RESOURCE = 0x3C
    SCRIPTFUNCTIONLIBRARIES = 0x3D
    EXTENSIONPACKAGES = 0x46
    SUBSYSTEM = 0x50


class MsgType(IntEnum):
    """Enumeration of message types (enum msgType in twDefinitions.h)."""
    UNKNOWN = 0
    REQUEST = 1
    RESPONSE = 2
    AUTH = 3
    BIND = 4
    MULTIPART_REQ = 5
    MULTIPART_RESP = 6


class MsgCode(IntEnum):
    """Enumeration of message codes (enum msgCodeEnum in twDefinitions.h)."""
    # HTTP Request Methods
    UNKNOWN = 0x00
    GET = 0x01
    PUT = 0x02
    POST = 0x03
    DEL = 0x04
    PATCH = 0x05
    BIND = 0x0A
    UNBIND = 0x0B
    AUTH = 0x14
    CLEAR_AUTH = 0x15
    KEEP_ALIVE = 0x1F
    # HTTP Success
    SUCCESS = 0x40
    CREATED = 0x41
    ACCEPTED = 0x42
    NO_CONTENT = 0x44
    PARTIAL_CONTENT = 0x46
    # HTTP Redirect
    MULTIPLE_CHOICES = 0x60
    MOVED_PERMANENTLY = 0x61
    FOUND = 0x62
    SEE_OTHER = 0x63
    NOT_MODIFIED = 0x64
    USE_PROXY = 0x65
    TEMPORARY_REDIRECT = 0x67
    # HTTP Client Error
    BAD_REQUEST = 0x80
    UNAUTHORIZED = 0x81
    BAD_OPTION = 0x82
    FORBIDDEN = 0x83
    NOT_FOUND = 0x84
    METHOD_NOT_ALLOWED = 0x85
    NOT_ACCEPTABLE = 0x86
    REQUEST_TIMEOUT = 0x88
    CONFLICT = 0x89
    PRECONDITION_FAILED = 0x8C
    ENTITY_TOO_LARGE = 0x8D
    UNSUPPORTED_CONTENT_FORMAT = 0x8F
    RANGE_NOT_SUPPORTED = 0x90
    # HTTP Server Error
    INTERNAL_SERVER_ERROR = 0xA0
    INVALID_SESSION = 0xA1
    BAD_GATEWAY = 0xA2
    SERVICE_UNAVAILABLE = 0xA3
    GATEWAY_TIMEOUT = 0xA4
    NOT_IMPLEMENTED = 0xA5
    # TWX Unique Errors
    COMM_ERROR = 0xE0
    SERVER_REFUSED = 0xE1
    SERVER_UNAVAILABLE = 0xE2
    COMM_TIMEOUT = 0xE3
    INVALID_PROTOCOL_VERSION = 0xE4
    # Local CSDK codes
    WROTE_TO_OFFLINE_MSG_STORE = 0xF0
    OFFLINE_MSG_STORE_FULL = 0xF1


class CharacteristicType(IntEnum):
    """Enumeration of characteristic types (enum characteristicEnum)."""
    PROPERTIES = 1
    SERVICES = 2
    EVENTS = 3


class LogLevel(IntEnum):
    """Enumeration of log levels (enum LogLevel in twDefinitions.h)."""
    TRACE = 0
    DEBUG = 1
    INFO = 2
    WARN = 3
    ERROR = 4
    FORCE = 5
    AUDIT = 6
