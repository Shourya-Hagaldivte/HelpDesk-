
from fastapi import APIRouter, HTTPException

from app.schemas.employee import EmployeeContext
from app.services.datasets import get_employee

router = APIRouter(tags=["Employees"])


@router.get("/employees/{employee_id}", response_model=EmployeeContext)
async def fetch_employee(employee_id: str) -> EmployeeContext:
    employee = get_employee(employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found in mock dataset.")
    return EmployeeContext(**employee)
