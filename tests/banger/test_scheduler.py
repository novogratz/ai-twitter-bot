"""The factory job shares the reply scheduler and stays off until it is switched on."""


def _ids(settings_override, **flags):
    import main
    settings_override(**flags)
    return [job.id for job in main.build_scheduler().get_jobs()]


def test_the_factory_job_is_off_until_enabled_and_replies_stay(settings_override):
    assert "banger_job" not in _ids(settings_override)
    invited = _ids(settings_override, BANGER_FACTORY_ENABLED=True, REPLY_INVITED_ONLY=True, REPLY_REVIEW_ONLY=False)
    assert "banger_job" in invited and "invited_help_job" in invited
    plain = _ids(settings_override, BANGER_FACTORY_ENABLED=True, REPLY_INVITED_ONLY=False, REPLY_REVIEW_ONLY=False)
    assert "banger_job" in plain and "direct_reply_job" in plain


def test_leftover_x_tabs_are_closed_on_a_timer(settings_override):
    import main
    settings_override(REPLY_INVITED_ONLY=True, REPLY_BROAD_DISCOVERY=True, REPLY_REVIEW_ONLY=False)
    jobs = {job.id: job for job in main.build_scheduler().get_jobs()}
    assert jobs["tab_trim_job"].trigger.interval.total_seconds() == 300
    assert "tab_trim_job" in {job.id for job in main.build_scheduler(reply_only=True).get_jobs()}


def test_reply_only_review_only_and_post_only(settings_override):
    import main
    settings_override(BANGER_FACTORY_ENABLED=True, REPLY_INVITED_ONLY=True, REPLY_REVIEW_ONLY=False)
    assert "banger_job" not in [job.id for job in main.build_scheduler(reply_only=True).get_jobs()]
    assert "invited_help_job" in [job.id for job in main.build_scheduler(reply_only=True).get_jobs()]
    posted = [job.id for job in main.build_scheduler(post_only=True).get_jobs()]
    assert "banger_job" in posted
    assert "invited_help_job" not in posted and "direct_reply_job" not in posted
    settings_override(REPLY_REVIEW_ONLY=True)
    assert "banger_job" not in [job.id for job in main.build_scheduler().get_jobs()]
