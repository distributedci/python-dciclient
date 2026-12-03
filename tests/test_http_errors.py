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

import json
import sys
from argparse import Namespace

import pytest
import requests
import responses
from unittest.mock import patch

from dciclient.shell import main
from dciclient.v1.shell_commands import component as component_commands
from dciclient.v1.shell_commands import job as job_commands
from dciclient.v1.shell_commands import purge as purge_commands
from dciclient.v1.shell_commands import topic as topic_commands


def _make_response(status_code, payload=None, reason=None):
    response = requests.Response()
    response.status_code = status_code
    response.reason = reason
    response._content = json.dumps(payload or {}).encode("utf-8")
    return response


def test_main_formats_http_error_raised_by_command(capsys):
    response = _make_response(500, {"detail": "Service unavailable"})
    error = requests.HTTPError("request failed", response=response)

    with patch.object(sys, "argv", ["dcictl", "topic-list"]), patch(
        "dciclient.shell.dci_context.build_context", return_value=object()
    ), patch("dciclient.shell.run", side_effect=error), pytest.raises(
        SystemExit
    ) as exit_error:
        main()

    assert exit_error.value.code == 1
    output = capsys.readouterr().err
    assert "HTTP 500" in output
    assert "Service unavailable" in output


def test_main_formats_http_error_during_context_build(capsys):
    response = _make_response(401, {"message": "Invalid credentials"})
    error = requests.HTTPError("request failed", response=response)

    with patch.object(sys, "argv", ["dcictl", "topic-list"]), patch(
        "dciclient.shell.dci_context.build_context", side_effect=error
    ), patch("dciclient.shell.run") as run, pytest.raises(SystemExit) as exit_error:
        main()

    assert exit_error.value.code == 1
    run.assert_not_called()
    output = capsys.readouterr().err
    assert "Authentication failed (HTTP 401)" in output
    assert "Invalid credentials" in output


@responses.activate
def test_main_formats_failed_sso_authentication(monkeypatch, capsys, tmp_path):
    sso_token_url = (
        "http://sso.example/auth/realms/redhat-external/"
        "protocol/openid-connect/token"
    )
    responses.add(
        responses.POST,
        sso_token_url,
        json={"message": "Invalid SSO credentials"},
        status=401,
    )
    monkeypatch.setenv("HOME", str(tmp_path))

    args = [
        "dcictl",
        "--sso-url",
        "http://sso.example",
        "--sso-username",
        "user",
        "--sso-password",
        "invalid",
        "topic-list",
    ]
    with patch.object(sys, "argv", args), pytest.raises(SystemExit) as exit_error:
        main()

    assert exit_error.value.code == 1
    output = capsys.readouterr().err
    assert "Authentication failed (HTTP 401)" in output
    assert "Invalid SSO credentials" in output
    assert responses.assert_call_count(sso_token_url, 1)


def test_job_update_handles_error_before_reading_response(capsys):
    response = _make_response(401, {"message": "Invalid signature"})
    args = Namespace(
        id="job-id",
        comment=None,
        status=None,
        state=None,
        tags=None,
        status_reason=None,
        configuration=None,
        name=None,
        url=None,
    )

    with patch("dciclient.v1.shell_commands.job.job.get", return_value=response) as get:
        with patch("dciclient.v1.shell_commands.job.job.update") as update:
            with pytest.raises(SystemExit):
                job_commands.update(object(), args)

    get.assert_called_once()
    update.assert_not_called()
    assert "Authentication failed (HTTP 401)" in capsys.readouterr().err


def test_component_update_handles_error_before_reading_response(capsys):
    response = _make_response(403, {"message": "Not allowed"})
    args = Namespace(
        id="component-id",
        display_name=None,
        type=None,
        url=None,
        state=None,
        data=None,
        tags=None,
        version=None,
    )

    with patch(
        "dciclient.v1.shell_commands.component.component.get",
        return_value=response,
    ):
        with patch("dciclient.v1.shell_commands.component.component.update") as update:
            with pytest.raises(SystemExit):
                component_commands.update(object(), args)

    update.assert_not_called()
    assert "Access denied (HTTP 403)" in capsys.readouterr().err


def test_job_output_handles_error_before_parsing_response(capsys):
    response = _make_response(500, {"detail": "Could not read job states"})
    args = Namespace(id="job-id")

    with patch(
        "dciclient.v1.shell_commands.job.job.list_jobstates",
        return_value=response,
    ):
        with patch("dciclient.v1.shell_commands.job.job.list_files") as list_files:
            with pytest.raises(SystemExit):
                job_commands.output(object(), args)

    list_files.assert_not_called()
    assert "Could not read job states" in capsys.readouterr().err


def test_download_pull_secret_handles_error_before_parsing_response(capsys):
    response = _make_response(500, {"detail": "Topic service unavailable"})
    args = Namespace(topic="topic-name", destination="unused.json")

    with patch("dciclient.v1.shell_commands.topic.topic.list", return_value=response):
        with pytest.raises(SystemExit):
            topic_commands.download_pull_secret(object(), args)

    assert "Topic service unavailable" in capsys.readouterr().err


def test_purge_handles_error_before_parsing_response(capsys):
    response = _make_response(500, {"detail": "Purge service unavailable"})
    args = Namespace(resource=None, force=False)

    with patch("dciclient.v1.shell_commands.purge.base.purge", return_value=response):
        with pytest.raises(SystemExit):
            purge_commands.purge(object(), args)

    assert "Purge service unavailable" in capsys.readouterr().err


def test_component_file_delete_returns_response_for_main_to_check():
    response = _make_response(204)
    args = Namespace(id="component-id", file_id="file-id", etag="etag")

    with patch(
        "dciclient.v1.shell_commands.component.component.file_delete",
        return_value=response,
    ):
        assert component_commands.file_delete(object(), args) is response
