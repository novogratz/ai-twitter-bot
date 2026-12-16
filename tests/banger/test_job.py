"""One turn does one thing, and an uncertain upload is checked before another post."""
from src.banger.job import decide
from src.banger.safety import warning_reason


def test_decide_checks_an_uncertain_upload_before_it_posts():
    assert decide(paused=False, uncertain=True, due=True, inbox=True, needs_qc=True,
                  fetch_due=True, report_due=True) == "reconcile"
    assert decide(paused=True, uncertain=True, due=True, inbox=False, needs_qc=False,
                  fetch_due=True, report_due=False) == "paused"
    assert decide(paused=False, uncertain=False, due=True, inbox=True, needs_qc=True,
                  fetch_due=True, report_due=True) == "publish"


def test_a_paused_factory_can_still_import_and_does_not_drive_chatgpt():
    assert decide(paused=True, uncertain=False, due=False, inbox=True, needs_qc=True,
                  fetch_due=True, report_due=True) == "import"
    assert decide(paused=True, uncertain=False, due=False, inbox=False, needs_qc=False,
                  fetch_due=True, report_due=False) == "paused"
    assert decide(paused=False, uncertain=False, due=False, inbox=False, needs_qc=False,
                  fetch_due=True, report_due=False) == "fetch"


def test_warning_reason_reads_the_interstitial_not_a_post():
    assert warning_reason("https://x.com/account/access", "") == "X account access warning"
    assert warning_reason("https://x.com/home", "This account is locked") == "X account warning"
    assert warning_reason("https://x.com/someone/status/1", "Elon posted a rocket and the crowd laughed") == ""
