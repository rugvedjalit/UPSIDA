from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    OFFICER = "officer"
    INVESTOR = "investor"

class ApplicationStatus(str, Enum):
    UNDER_REVIEW = "Under Review"
    APPROVED = "Approved"
    REJECTED = "Rejected"
