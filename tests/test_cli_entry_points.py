from importlib.metadata import entry_points

import pytest

from stripe_decisions import cli, demo


def command(name):
    matches = entry_points(group="console_scripts", name=name)
    assert len(matches) == 1, f"Missing package entry point: {name}"
    return next(iter(matches)).load()


def test_run_demo_defaults_to_one_dry_run_with_fixtures(monkeypatch):
    def run_demo(mode, scenario, *, offline, dry_run):
        assert (mode, scenario, offline, dry_run) == ("rules", "small-duplicate", True, True)
        return {"matched": 1, "total": 1}

    monkeypatch.setattr(demo, "run_demo", run_demo)
    assert command("run-demo")([]) == 0


def test_run_demo_accepts_a_model_and_scenario_and_reports_mismatches(monkeypatch):
    def run_demo(mode, scenario, *, offline, dry_run):
        assert (mode, scenario, offline, dry_run) == ("jev", "upgrade-proration", True, True)
        return {"matched": 0, "total": 1}

    monkeypatch.setattr(demo, "run_demo", run_demo)
    assert command("run-demo")(["--mode", "jev", "--scenario", "upgrade-proration"]) == 1


@pytest.mark.parametrize("args", [["S1"], ["S3"], ["refund-verification"]])
def test_short_demo_rejects_non_fixture_names(args, capsys):
    with pytest.raises(SystemExit) as exc:
        command("run-demo")(["--scenario", *args])
    assert exc.value.code == 2
    assert "invalid choice" in capsys.readouterr().err


def test_full_demo_rejects_old_scenario_ids(capsys):
    with pytest.raises(SystemExit) as exc:
        cli.main(["demo", "--scenario", "S9"])
    assert exc.value.code == 2
    assert "invalid choice" in capsys.readouterr().err


def test_register_workflows_dispatches_registration(monkeypatch):
    def register(args):
        assert args.action == "register"
        return 2

    monkeypatch.setattr(cli, "cmd_conductor", register)
    assert command("register-workflows")([]) == 2


def test_start_workers_dispatches_to_existing_worker_runner(monkeypatch):
    monkeypatch.setattr(cli, "cmd_workers", lambda _: 0)
    assert command("start-workers")([]) == 0


@pytest.mark.parametrize("name", ["register-workflows", "start-workers", "run-demo"])
def test_entry_point_help_does_not_run_the_command(name, capsys):
    with pytest.raises(SystemExit) as exc:
        command(name)(["--help"])
    assert exc.value.code == 0
    assert f"usage: {name}" in capsys.readouterr().out


def test_existing_demo_cli_keeps_its_stripe_defaults(monkeypatch):
    def run_demo(mode, scenario, *, offline, dry_run):
        assert (mode, scenario, offline, dry_run) == ("rules", None, False, True)
        return {"matched": 8, "total": 8}

    monkeypatch.setattr(demo, "run_demo", run_demo)
    assert cli.main(["demo"]) == 0
