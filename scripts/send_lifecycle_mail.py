import os
import sys

sys.path.insert(0, "src")

from nonprofit_mail import MailEvent, configured_infrai, register_templates, send_event


def main() -> None:
    recipient = os.environ["DONOR_EMAIL"]
    infrai = configured_infrai()
    template_ids = register_templates(infrai)
    message_id = send_event(
        infrai,
        MailEvent(kind="donation", recipient=recipient, amount_cents=2500, campaign_name="Spring appeal"),
        template_ids,
    )
    print(f"sent donor receipt: {message_id}")


if __name__ == "__main__":
    main()
