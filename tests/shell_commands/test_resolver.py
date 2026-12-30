# -*- encoding: utf-8 -*-
#
# Copyright 2026 Red Hat, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import argparse
import json
import re
import uuid
from unittest.mock import patch

import pytest
import requests

from dciclient.v1.shell_commands import cli
from dciclient.v1.shell_commands import resolver
from dciclient.v1.shell_commands import runner


def _make_response(status_code, payload=None):
    response = requests.Response()
    response.status_code = status_code
    response._content = json.dumps(payload or {}).encode("utf-8")
    return response


# Unit tests, no control server required.


def test_is_uuid():
    assert resolver.is_uuid(str(uuid.uuid4()))
    assert resolver.is_uuid(str(uuid.uuid4()).upper())
    assert not resolver.is_uuid("admin")
    assert not resolver.is_uuid("foo_topic")
    assert not resolver.is_uuid("")
    assert not resolver.is_uuid(uuid.uuid4().hex)
    assert not resolver.is_uuid(str(uuid.uuid4())[:-1])
    assert not resolver.is_uuid(str(uuid.uuid4()) + "extra")


def test_close_matches():
    names = ["myteam", "mytopic", "other"]
    assert resolver.close_matches("mytem", names) == ["myteam"]
    assert resolver.close_matches("mytean", names) == ["myteam"]
    assert resolver.close_matches("nothingalike", names) == []


def test_resolve_passes_uuids_through_untouched():
    team_id = str(uuid.uuid4())
    args = argparse.Namespace(command="team-show", id=team_id)

    with patch("dciclient.v1.shell_commands.resolver.base.list") as mock_list:
        assert resolver.resolve(object(), args) is args

    mock_list.assert_not_called()
    assert args.id == team_id


def test_resolve_replaces_unique_name_by_id():
    team_id = str(uuid.uuid4())
    args = argparse.Namespace(command="team-show", id="admin")

    with patch(
        "dciclient.v1.shell_commands.resolver.base.list",
        return_value=_make_response(200, {"teams": [{"id": team_id, "name": "admin"}]}),
    ) as mock_list:
        resolver.resolve(object(), args)

    assert args.id == team_id
    mock_list.assert_called_once()


def test_resolve_option_by_name():
    team_id = str(uuid.uuid4())
    args = argparse.Namespace(command="user-create", team_id="admin")

    with patch(
        "dciclient.v1.shell_commands.resolver.base.list",
        return_value=_make_response(200, {"teams": [{"id": team_id, "name": "admin"}]}),
    ):
        resolver.resolve(object(), args)

    assert args.team_id == team_id


def test_resolve_scoped_file_by_name():
    job_id = str(uuid.uuid4())
    file_id = str(uuid.uuid4())
    context = object()
    args = argparse.Namespace(
        command="job-download-file", id=job_id, file_id="res_junit.xml", target="/tmp/x"
    )

    with patch(
        "dciclient.v1.shell_commands.resolver.base.list",
        return_value=_make_response(
            200, {"files": [{"id": file_id, "name": "res_junit.xml"}]}
        ),
    ) as mock_list:
        resolver.resolve(context, args)

    assert args.file_id == file_id
    mock_list.assert_called_once_with(
        context, "jobs", where="name:res_junit.xml", id=job_id, subresource="files"
    )


def test_resolve_ignores_wildcard_partial_matches(capsys):
    # The server treats a trailing '*' as a substring wildcard, so a
    # value like 'prod*' must not resolve to 'prod-v1'.
    args = argparse.Namespace(command="product-show", id="prod*")

    with patch(
        "dciclient.v1.shell_commands.resolver.base.list",
        side_effect=[
            _make_response(200, {"products": [{"id": "id1", "name": "prod-v1"}]}),
            _make_response(200, {"products": []}),
        ],
    ):
        with pytest.raises(SystemExit) as exit_error:
            resolver.resolve(object(), args)

    assert exit_error.value.code == 1
    assert "no product named 'prod*'" in capsys.readouterr().err


def test_resolve_matches_name_case_insensitively():
    team_id = str(uuid.uuid4())
    args = argparse.Namespace(command="team-show", id="Admin")

    with patch(
        "dciclient.v1.shell_commands.resolver.base.list",
        return_value=_make_response(
            200, {"teams": [{"id": team_id, "name": "admin"}]}
        ),
    ):
        resolver.resolve(object(), args)

    assert args.id == team_id


def test_resolve_unknown_name_exits_with_suggestion(capsys):
    args = argparse.Namespace(command="team-show", id="mytem")

    with patch(
        "dciclient.v1.shell_commands.resolver.base.list",
        side_effect=[
            _make_response(200, {"teams": []}),
            _make_response(200, {"teams": [{"id": "id", "name": "myteam"}]}),
        ],
    ):
        with pytest.raises(SystemExit) as exit_error:
            resolver.resolve(object(), args)

    assert exit_error.value.code == 1
    output = capsys.readouterr().err
    assert "no team named 'mytem'" in output
    assert "Did you mean: 'myteam'?" in output


def test_resolve_unknown_name_without_suggestion(capsys):
    args = argparse.Namespace(command="team-show", id="nope")

    with patch(
        "dciclient.v1.shell_commands.resolver.base.list",
        side_effect=[
            _make_response(200, {"teams": []}),
            _make_response(200, {"teams": []}),
        ],
    ):
        with pytest.raises(SystemExit) as exit_error:
            resolver.resolve(object(), args)

    assert exit_error.value.code == 1
    output = capsys.readouterr().err
    assert "no team named 'nope'" in output
    assert "Did you mean" not in output


def test_resolve_ambiguous_name_exits(capsys):
    args = argparse.Namespace(command="remoteci-show", id="rci")
    matches = [
        {"id": "id1", "name": "rci"},
        {"id": "id2", "name": "rci"},
    ]

    with patch(
        "dciclient.v1.shell_commands.resolver.base.list",
        return_value=_make_response(200, {"remotecis": matches}),
    ):
        with pytest.raises(SystemExit) as exit_error:
            resolver.resolve(object(), args)

    assert exit_error.value.code == 1
    output = capsys.readouterr().err
    assert "'rci' is ambiguous, 2 remotecis match:" in output
    assert "rci (id1)" in output
    assert "rci (id2)" in output


def test_resolve_propagates_http_errors(capsys):
    args = argparse.Namespace(command="team-show", id="foo")

    with patch(
        "dciclient.v1.shell_commands.resolver.base.list",
        return_value=_make_response(401, {"message": "Invalid signature"}),
    ):
        with pytest.raises(SystemExit) as exit_error:
            resolver.resolve(object(), args)

    assert exit_error.value.code == 1
    assert "Authentication failed (HTTP 401)" in capsys.readouterr().err


def test_jobs_stay_id_only():
    args = argparse.Namespace(command="job-show", id="not-a-job-name")

    with patch("dciclient.v1.shell_commands.resolver.base.list") as mock_list:
        resolver.resolve(object(), args)

    mock_list.assert_not_called()
    assert args.id == "not-a-job-name"


def test_components_stay_id_only():
    args = argparse.Namespace(command="component-show", id="not-a-component-name")

    with patch("dciclient.v1.shell_commands.resolver.base.list") as mock_list:
        resolver.resolve(object(), args)

    mock_list.assert_not_called()
    assert args.id == "not-a-component-name"


def test_jobstates_and_standalone_files_stay_id_only():
    args = argparse.Namespace(
        command="job-upload-file", job_id="job", jobstate_id="jobstate"
    )
    with patch("dciclient.v1.shell_commands.resolver.base.list") as mock_list:
        resolver.resolve(object(), args)
    mock_list.assert_not_called()

    args = argparse.Namespace(command="file-show", id="file-id")
    with patch("dciclient.v1.shell_commands.resolver.base.list") as mock_list:
        resolver.resolve(object(), args)
    mock_list.assert_not_called()


# Mapping consistency: every id bearing argument of every dcictl command
# must either be resolved by the resolver or be a known id-only
# exception, so that adding a command cannot drift silently.


class _UsageError(Exception):
    pass


_DUMMY_VALUES = {"value": "1.0"}

_ID_ONLY_PREFIXES = ("component-", "file-", "job-", "jobstate-",
                     "event-permission-")
_ID_ONLY_ATTRS = ("job_id", "jobstate_id")


def _strict_error(self, message):
    raise _UsageError(message)


def _parse_command(command):
    """parse_arguments for `command`, filling required arguments."""
    arguments = [command]
    original_error = argparse.ArgumentParser.error
    argparse.ArgumentParser.error = _strict_error
    try:
        for _ in range(30):
            try:
                return cli.parse_arguments(arguments, environment={})
            except _UsageError as exc:
                match = re.search(r"arguments are required: (.+)$", str(exc))
                assert match, "unexpected argument parsing error: %s" % exc
                positionals = []
                for name in match.group(1).split(", "):
                    if name.startswith("--"):
                        arguments.extend([name, _DUMMY_VALUES.get(name, "dummy")])
                    else:
                        positionals.append(_DUMMY_VALUES.get(name, "dummy"))
                arguments.extend(positionals)
        raise AssertionError("unable to parse command %s" % command)
    finally:
        argparse.ArgumentParser.error = original_error


def _is_handled(command, attr):
    if attr in resolver.OPTION_ATTRS:
        return True
    if attr == "id":
        return (
            resolver.primary_resource(command) is not None
            or command.startswith(_ID_ONLY_PREFIXES)
        )
    if attr == "file_id":
        return command in resolver.FILE_SCOPES or command.startswith("file-")
    return attr in _ID_ONLY_ATTRS


def test_every_id_argument_is_known_to_the_resolver():
    for command in sorted(runner.command_function):
        args = _parse_command(command)
        assert args.command == command
        for attr in vars(args):
            # dci_* and sso_* are global authentication options, not
            # resource references.
            if attr.startswith("dci_") or attr.startswith("sso_"):
                continue
            if attr in ("id", "job_id") or attr.endswith("_id"):
                assert _is_handled(command, attr), (command, attr)


def test_resolver_tables_match_existing_commands():
    commands = set(runner.command_function)

    for command in resolver.ID_OVERRIDES:
        assert command in commands
    for command in resolver.FILE_SCOPES:
        assert command in commands
    for prefix, resource in resolver.ID_PREFIXES:
        assert any(command.startswith(prefix) for command in commands), prefix
        assert resource in resolver.RESOURCES
    for resource in resolver.OPTION_ATTRS.values():
        assert resource in resolver.RESOURCES


# Integration tests, run against a provisioned control server.


def test_show_team_by_name(runner, team_admin_id):
    team = runner.invoke(["team-show", "admin"])["team"]
    assert team["id"] == team_admin_id


def test_show_team_by_id_still_works(runner):
    team = runner.invoke(["team-create", "--name", "foo"])["team"]
    result = runner.invoke(["team-show", team["id"]])["team"]
    assert result["name"] == "foo"


def test_show_user_by_login(runner):
    user = runner.invoke(["user-show", "admin"])["user"]
    assert user["name"] == "admin"


def test_show_topic_by_name(runner, topic_id, topic):
    result = runner.invoke(["topic-show", topic])["topic"]
    assert result["id"] == topic_id


def test_show_product_by_name(runner, product_id):
    result = runner.invoke(["product-show", "dci_product"])["product"]
    assert result["id"] == product_id


def test_show_remoteci_by_name(runner, remoteci_id):
    result = runner.invoke(["remoteci-show", "remoteci"])["remoteci"]
    assert result["id"] == remoteci_id


def test_show_feeder_by_name(runner, feeder):
    result = runner.invoke(["feeder-show", "feeder"])["feeder"]
    assert result["id"] == feeder["id"]


def test_show_pipeline_by_name(runner, team_admin_id):
    pipeline = runner.invoke(
        ["pipeline-create", "--name", "pl", "--team-id", "admin"]
    )["pipeline"]
    result = runner.invoke(["pipeline-show", "pl"])["pipeline"]
    assert result["id"] == pipeline["id"]
    assert pipeline["team_id"] == team_admin_id


def test_component_list_by_topic_name(runner, topic, components_ids):
    components = runner.invoke(["component-list", "--topic-id", topic])["components"]
    assert len(components) == 2


def test_product_attach_team_by_name(runner, product_id, team_id):
    result = runner.invoke(
        ["product-attach-team", "dci_product", "--team-id", "tname"]
    )
    assert result["product_id"] == product_id
    assert result["team_id"] == team_id


def test_topic_create_with_product_name(runner, product_id):
    topic = runner.invoke(
        ["topic-create", "--name", "osp", "--product-id", "dci_product"]
    )["topic"]
    assert topic["product_id"] == product_id


def test_remoteci_attach_user_by_name(runner, remoteci_id):
    # The server ignores the user_id of the request body and attaches
    # the calling admin user instead.
    admin = runner.invoke(["user-show", "admin"])["user"]
    result = runner.invoke(["remoteci-attach-user", "remoteci", "--user-id", "user"])
    assert result["remoteci_id"] == remoteci_id
    assert result["user_id"] == admin["id"]


def test_event_permission_create_with_remoteci_name(runner, team_id):
    remoteci = runner.invoke(
        ["remoteci-create", "--name", "rci", "--team-id", team_id]
    )["remoteci"]
    permission = runner.invoke(
        ["event-permission-create", "--remoteci-id", "rci", "--event", "topic.#"]
    )["event_permission"]
    assert permission["remoteci_id"] == remoteci["id"]


def test_job_download_file_by_name(runner, job_id, tmp_path):
    target = str(tmp_path / "out")
    runner.invoke_raw(
        ["job-download-file", job_id, "--file-id", "res_junit.xml", "--target", target]
    )
    with open(target) as f:
        assert "testsuite" in f.read()


def test_unknown_name_exits(runner, capsys):
    with pytest.raises(SystemExit) as exit_error:
        runner.invoke(["team-show", "nope"])
    assert exit_error.value.code == 1
    assert "no team named 'nope'" in capsys.readouterr().err


def test_unknown_name_suggests_close_match(runner, capsys):
    runner.invoke(["team-create", "--name", "myteam"])
    with pytest.raises(SystemExit) as exit_error:
        runner.invoke(["team-show", "mytem"])
    assert exit_error.value.code == 1
    assert "Did you mean: 'myteam'?" in capsys.readouterr().err


def test_ambiguous_name_exits(runner, team_id, team_admin_id, capsys):
    rci1 = runner.invoke(
        ["remoteci-create", "--name", "rci", "--team-id", team_id]
    )["remoteci"]
    rci2 = runner.invoke(
        ["remoteci-create", "--name", "rci", "--team-id", team_admin_id]
    )["remoteci"]
    with pytest.raises(SystemExit) as exit_error:
        runner.invoke(["remoteci-show", "rci"])
    assert exit_error.value.code == 1
    output = capsys.readouterr().err
    assert "'rci' is ambiguous, 2 remotecis match:" in output
    assert rci1["id"] in output
    assert rci2["id"] in output


def test_job_show_unknown_name_is_not_resolved(runner):
    result = runner.invoke_raw(["job-show", "not-a-job-name"])
    assert result.status_code == 404
