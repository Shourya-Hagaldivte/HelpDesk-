
from pydantic import BaseModel


class EmployeeContext(BaseModel):
    employee_id: str
    department: str
    location: str
    job_level: str
    primary_device_os: str
