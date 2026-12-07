import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from nonprofit_mail import MailEvent, choose_template, send_event


class FakeEmail:
    def __init__(self):
        self.delivered = []

    def send(self, **payload):
        self.delivered.append(payload)
        return "message-1"


class FakeInfrai:
    def __init__(self):
        self.email = FakeEmail()


def test_lifecycle_decision_and_rendered_receipt():
    infrai = FakeInfrai()
    event = MailEvent(kind="donation", recipient="donor@example.org", amount_cents=2500)

    assert choose_template(event) == "donor-receipt"
    assert send_event(infrai, event, {"donor-receipt": "template-1"}) == "message-1"
    fake_email = getattr(infrai, "email")
    assert fake_email.delivered == [{
        "to": "donor@example.org",
        "template_id": "template-1",
        "template_vars": {"amount": "$25.00", "campaign": "our community"},
    }]


def test_other_lifecycle_events_select_their_templates():
    assert choose_template(MailEvent("volunteer_shift", "volunteer@example.org")) == "volunteer-reminder"
    assert choose_template(MailEvent("campaign_report", "board@example.org", campaign_name="Spring")) == "campaign-report"
