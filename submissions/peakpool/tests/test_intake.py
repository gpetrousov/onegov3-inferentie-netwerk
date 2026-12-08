from peakpool.contract import Decision, Request
from peakpool.router.intake import intake


def make_request(data_class="intern", task_type="chat", tokens_in=1_000, requesting_org="uitvoering"):
    return Request("r1", requesting_org, data_class, "interactief", task_type, tokens_in, 200)


def test_no_data_class_is_refused():
    result = intake(make_request(data_class=None), "uitvoering")
    assert isinstance(result, Decision)
    assert result.outcome == "refused"


def test_unknown_data_class_is_refused():
    result = intake(make_request(data_class="geheim"), "uitvoering")
    assert result.outcome == "refused"


def test_client_supplied_org_is_ignored():
    request, _, _ = intake(make_request(requesting_org="ministerie"), "uitvoering")
    assert request.requesting_org == "uitvoering"


def test_model_size_follows_the_task_table():
    assert intake(make_request(task_type="chat"), "uitvoering")[1] == "middel"
    assert intake(make_request(task_type="analyse"), "uitvoering")[1] == "groot"
    assert intake(make_request(task_type="samenvatten", tokens_in=5_000), "uitvoering")[1] == "klein"
    assert intake(make_request(task_type="samenvatten", tokens_in=20_000), "uitvoering")[1] == "middel"


def test_unknown_task_is_refused():
    result = intake(make_request(task_type="dichten"), "uitvoering")
    assert result.outcome == "refused"
