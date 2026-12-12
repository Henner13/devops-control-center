from datetime import datetime

from pydantic import BaseModel, model_validator

from app.models.action_logs import ActionEnum
from app.services.validators import validate_package_name


class ActionCreate(BaseModel):
    action: ActionEnum
    package: str | None = None

    @model_validator(mode="after")
    def check_package(self):
        if self.action == ActionEnum.install_package:
            if self.package is None:
                raise ValueError("package is required")
            validate_package_name(self.package)
        elif self.package is not None:
            raise ValueError("package is only valid for install_package")
        return self


class ActionResponse(BaseModel):
    id: int
    server_id: int
    user_id: int
    action: ActionEnum
    parameters: str | None
    status: str
    output: str | None
    created_at: datetime
    finished_at: datetime | None

    model_config = {
        "from_attributes": True
    }
