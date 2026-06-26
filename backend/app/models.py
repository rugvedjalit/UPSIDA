# Backward compatibility wrapper for old import structure
from app.shared.base_model import Base

from app.modules.auth.models import User
from app.modules.investors.models import Investor
from app.modules.plots.models import Plot, IndustrialArea
from app.modules.applications.models import Application
from app.modules.leases.models import Lease, LeasePayment, Payment
from app.modules.grievances.models import Complaint, GrievanceFeedback
from app.modules.service_requests.models import ServiceRequest
from app.modules.faqs.models import FAQ
from app.modules.telephony.models import CallLog, Campaign, CampaignTarget, NotificationLog
