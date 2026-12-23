"""An Ansible PLAY RECAP counts as a failure only when a count says so.

Every recap prints `unreachable=N    failed=N` for each host, so the loop guard's `failed`
marker read a successful run (`failed=0`) as a failing output, and repeated successful runs as a
repetitive loop."""
import pytest

from tokeneconomizer.loopguard import turn
from tokeneconomizer.loopguard.state import SpiralState


def _recap(unreachable=0, failed=0):
    return ("PLAY RECAP *****************************************************************\n"
            f"web1 : ok=12   changed=3    unreachable={unreachable}    failed={failed}    "
            "skipped=2    rescued=0    ignored=0\n")


def _twice(output):
    st = SpiralState()
    for _ in range(2):
        st.update("bash", {"command": "ansible-playbook site.yml"}, output)
    return st.error_outputs, st.repeated_fail_sigs


def test_a_successful_recap_is_not_a_failing_output():
    assert _twice(_recap()) == (0, 0)


@pytest.mark.parametrize("counts", [dict(failed=1), dict(failed=10), dict(unreachable=1),
                                    dict(unreachable=2, failed=3)])
def test_a_recap_with_a_failed_or_unreachable_host_counts(counts):
    assert _twice(_recap(**counts)) == (2, 1)


def test_a_successful_recap_leaves_a_piped_run_ending_green():
    # `| tail` hides the exit status, so the output's markers say how the check went.
    g = turn.TurnGuard(turn_key="t")
    g.fold("Edit", {"file_path": "/w/tests/verify.yml", "old_string": "x",
                    "new_string": "y"}, "ok")
    g.fold("Bash", {"command": "pytest -q | tail -3"}, _recap())
    assert g.verifications == 1 and g.resolved_proxy()
