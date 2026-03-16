from datetime import datetime, time, date, timezone
from typing import Literal, Optional
from numpy import integer
from pydantic import BaseModel, NonNegativeInt, NonNegativeFloat, Field, confloat, model_validator, field_validator, EmailStr, ConfigDict
import logging
import re

logger = logging.getLogger(__name__)
# logger.setLevel(logging.INFO)

class Job(BaseModel):
    name: str
    last_updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc))
    store_code: str
    job_number: str
    organiser: str
    date_of_job: date
    po_received: Optional[Literal['Request PO', 'PO Requested', 'Received']] = None
    students_organised: Optional[Literal['Posted Store',
                                         'In Progress', 'Completed', 'Issue']] = None
    report_to: Optional[str] = None
    bins: Optional[NonNegativeInt] = None
    minutes_bin: Optional[NonNegativeFloat] = None
    counters_required: Optional[NonNegativeInt] = Field(default=0)
    scanners_required: Optional[NonNegativeInt] = Field(default=0)
    auditors_controllers_required: Optional[NonNegativeInt] = Field(default=0)
    assistant_coords: Optional[NonNegativeInt] = Field(default=0)
    coordinators_required: Optional[NonNegativeInt] = Field(default=0)
    order_number: Optional[str] = None
    report_to_store_at: time
    start_at: time
    confirmation_time: time
    minimum_hours: NonNegativeFloat
    external_board_id: str

class Store(BaseModel):
    regional_admin_manager: str
    last_updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc))
    store_code: str
    store_name: str
    street: str
    suburb: str
    store_admin_manager: str
    store_manager: str
    store_cell_no: Optional[str] = None
    store_tel_no: Optional[str] = None
    store_fax_number: Optional[str] = None
    division: str
    region: str
    regional_manager: str
    ram_tel_number: str
    telephone_number: Optional[str] = None


class Financials(BaseModel):
    job_number: str
    status: Literal[
        'Pre-Planning', 'Planning', 'Students Ready', 'In Progress',
        'To Be Invoiced', 'Invoiced', 'Payment Received', 'Stuck',
        'Cancelled'
    ]
    last_updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc))
    counter_cost_hr: Optional[NonNegativeFloat] = None
    counter_rate: Optional[NonNegativeFloat] = None
    scanner_cost_hr: Optional[NonNegativeFloat] = None
    auditor_controller_cost_hr: Optional[NonNegativeFloat] = None
    co_ordinator_cost_hr: Optional[NonNegativeFloat] = None
    assistant_co_ordinator_co_hr: Optional[NonNegativeFloat] = None
    date_invoiced: Optional[date] = None
    date_paid: Optional[date] = None
    scanner_rate: Optional[NonNegativeFloat] = None
    co_ordinator_rate: Optional[NonNegativeFloat] = None
    auditor_controller_rate: Optional[NonNegativeFloat] = None
    method_of_payment: Optional[Literal['EFT', 'Cash']] = None
    updates_amount: Optional[NonNegativeFloat] = None
    paysheet_amount: Optional[NonNegativeFloat] = None
    invoice_number: Optional[str] = None
    

class Feedback(BaseModel):
    job_number: str
    last_updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc))
    stocktake_feedback: Optional[str] = None
    rating_out_of_5: Optional[confloat(ge=0, le=5)] = None  # 0-5 rating constraint
    sentiment_detection: Optional[str] = None
    respondent: Optional[str] = None
    respondent_role: Optional[str] = None
    date_of_interview: Optional[date] = None
    time_of_interview: Optional[time] = None

class ActiveList(BaseModel):
    surname: str
    first_name: str
    last_updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc))
    das_number: str
    beneficiary_number: Optional[str] = None
    status: Optional[Literal['Deceased', 'Active',
                             'Blacklisted', 'Suspended']] = 'Active'
    t_shirt_size: Optional[str] = Field(alias="T Shirt Size")
    overall_size: Optional[str] = Field(alias="Overall Size")
    suspension_start: Optional[date] = Field(alias="Suspension - Start", default=None)
    suspension_end: Optional[date] = Field(alias="Suspension - End", default=None)
    suspended_by: Optional[str] = Field(alias="Suspended/Blacklisted By", default=None)
    suspension_reason: Optional[str] = Field(
        alias="Reasons for Suspension/Blacklisting", default=None)
    suspension_approved_by: Optional[str] = Field(
        alias="Suspension/Blacklisting Approved By", default=None)
    student_level: Optional[Literal['COUNTER', 'SCANNER',
                                    'AUDITOR', 'ASS COORD', 'COORD']] = 'COUNTER'
    availability_for_jobs: Optional[Literal['WEEKENDS', 'MONDAYS ONLY',
                                            'ALL DAYS', 'SUNDAYS ONLY', 'SATURDAYS ONLY', '']] = None
    group_name: Optional[str] = 'SB'
    contact_number: Optional[str] = None
    secondary_contact_number: Optional[str] = None
    location: Optional[str] = None
    id: str
    group_leader: Optional[str] = None
    blacklisted_since: Optional[date] = None
    street: Optional[str] = None
    suburb: Optional[str] = Field(alias="Suburb/Township", default=None)
    city: Optional[str] = Field(alias="City/Town", default=None)
    postal_code: Optional[str] = None
    email: Optional[EmailStr] = None
    model_config = ConfigDict(populate_by_name=True)

    @field_validator("id")
    def validate_sa_id(cls, v):
        # Must be 13 digits
        if not re.fullmatch(r"\d{13}", v):
            raise ValueError("SA ID must be exactly 13 digits")
        return v

    @field_validator("das_number")
    def validate_activelist_das_number(cls, v):
        return validate_numbers_only_field(v)

    # Add validators to handle empty strings
    @field_validator("email", mode="before")
    @classmethod
    def validate_email(cls,v):
        if v == "" or v is None:
            return None
        # Basic email validation - you can make this more sophisticated
        if "@" not in v:
            raise ValueError("An email address must have an @-sign.")
        return v

    @field_validator("blacklisted_since", mode="before")
    @classmethod
    def validate_blacklisted_since(cls,v):
        if v == "" or  v is None:
            return None
        return v

