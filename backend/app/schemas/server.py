import re

from enum import Enum

from pydantic import (
    BaseModel,
    Field,
    IPvAnyAddress,
    field_validator
)


class EnvironmentEnum(str, Enum):
    development = "development"
    preproduction = "preproduction"
    production = "production"


class DeviceTypeEnum(str, Enum):
    server = "server"
    workstation = "workstation"


class StatusEnum(str, Enum):
    online = "online"
    offline = "offline"
    unknown = "unknown"


def validate_hostname_value(
    hostname: str
) -> str:

    hostname = hostname.strip().lower()

    pattern = (
        r"^(?!-)"
        r"[a-z0-9-]+"
        r"(\.[a-z0-9-]+)*"
        r"(?<!-)$"
    )

    if not re.match(pattern, hostname):
        raise ValueError(
            "Invalid hostname format"
        )

    return hostname


class ServerCreate(BaseModel):

    name: str = Field(
        min_length=3,
        max_length=100
    )

    hostname: str = Field(
        min_length=3,
        max_length=255
    )

    ip_address: IPvAnyAddress

    ssh_port: int = Field(
        default=22,
        ge=1,
        le=65535
    )

    os_name: str = Field(
        min_length=2,
        max_length=50
    )

    os_version: str = Field(
        min_length=1,
        max_length=50
    )

    environment: EnvironmentEnum

    device_type: DeviceTypeEnum = DeviceTypeEnum.server

    group_id: int | None = None

    description: str | None = Field(
        default=None,
        max_length=255
    )

    @field_validator("hostname")
    @classmethod
    def validate_hostname(
        cls,
        hostname: str
    ) -> str:
        return validate_hostname_value(hostname)


class ServerUpdate(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=3,
        max_length=100
    )

    hostname: str | None = Field(
        default=None,
        min_length=3,
        max_length=255
    )

    ip_address: IPvAnyAddress | None = None

    ssh_port: int | None = None

    os_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=50
    )

    os_version: str | None = Field(
        default=None,
        min_length=1,
        max_length=50
    )

    environment: EnvironmentEnum | None = None

    device_type: DeviceTypeEnum | None = None

    group_id: int | None = None

    status: StatusEnum | None = None

    description: str | None = Field(
        default=None,
        max_length=255
    )

    # Los campos se pueden omitir, pero no enviar como null
    # (salvo description, que es opcional en la base de datos)
    @field_validator(
        "name",
        "hostname",
        "ip_address",
        "ssh_port",
        "os_name",
        "os_version",
        "environment",
        "device_type",
        "status",
        mode="before"
    )
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Field cannot be null")
        return value

    @field_validator("hostname")
    @classmethod
    def validate_hostname(
        cls,
        hostname: str
    ) -> str:
        return validate_hostname_value(hostname)


class ServerResponse(BaseModel):

    id: int

    name: str

    hostname: str

    ip_address: IPvAnyAddress

    ssh_port: int

    os_name: str

    os_version: str

    environment: EnvironmentEnum

    status: StatusEnum

    device_type: DeviceTypeEnum

    group_id: int | None

    description: str | None

    created_by: int

    model_config = {
        "from_attributes": True
    }
