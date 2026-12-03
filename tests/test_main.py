# -*- encoding: utf-8 -*-
#
# Copyright 2015-2016 Red Hat, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.

import json
import sys

import pytest
import requests
from mock import patch

from dciclient.shell import main


def _make_response(status_code, payload=None, reason=None):
    response = requests.Response()
    response.status_code = status_code
    response.reason = reason
    response.url = "http://dci.example/api/v1/topics"
    response._content = json.dumps(payload or {}).encode("utf-8")
    return response


def _invoke_cli_with_response(response):
    with patch.object(sys, "argv", ["dcictl", "topic-list"]):
        with patch("dciclient.shell.dci_context.build_context", return_value=object()):
            with patch("dciclient.shell.run", return_value=response):
                main()


@patch("dciclient.shell.print_response")
@patch("dciclient.shell.run")
def test_build_valid_remoteci_context(
    mock_run, mock_printer, remoteci_id, remoteci_api_secret
):
    test_args = [
        "dcictl",
        "--dci-client-id",
        remoteci_id,
        "--dci-api-secret",
        remoteci_api_secret,
        "component-list",
        "--topic-id",
        "id",
    ]
    with patch.object(sys, "argv", test_args):
        main()
    assert mock_run.called
    assert mock_run.call_args_list[0][0][0] is not None
    assert mock_printer.called


def test_main_authentication_failure_prints_friendly_error(capsys):
    response = _make_response(401, {"message": "Invalid signature"}, "Unauthorized")

    with patch("dciclient.shell.print_response") as mock_printer:
        with pytest.raises(SystemExit) as error:
            _invoke_cli_with_response(response)

    assert error.value.code == 1
    output = capsys.readouterr().err
    assert "Authentication failed (HTTP 401)" in output
    assert "Invalid signature" in output
    assert not mock_printer.called


def test_main_forbidden_prints_friendly_error(capsys):
    response = _make_response(403, reason="Forbidden")

    with pytest.raises(SystemExit) as error:
        _invoke_cli_with_response(response)

    assert error.value.code == 1
    assert "Access denied (HTTP 403)" in capsys.readouterr().err


def test_main_other_http_error_includes_status_and_detail(capsys):
    response = _make_response(
        500, {"detail": "Service unavailable"}, "Internal Server Error"
    )

    with pytest.raises(SystemExit) as error:
        _invoke_cli_with_response(response)

    assert error.value.code == 1
    output = capsys.readouterr().err
    assert "HTTP 500 Internal Server Error" in output
    assert "Service unavailable" in output


def test_main_successful_response_still_uses_printer():
    response = _make_response(200, {"topics": []})
    with patch("dciclient.shell.print_response") as mock_printer:
        _invoke_cli_with_response(response)

    assert mock_printer.called
