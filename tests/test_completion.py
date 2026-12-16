# -*- encoding: utf-8 -*-
#
# Copyright 2026 Red Hat, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain a
# copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.

import os

import pytest

import dciclient

_CANDIDATES = [
    # Source tree / sdist layout.
    os.path.join(
        os.path.dirname(os.path.abspath(dciclient.__file__)),
        "completion",
        "dcictl",
    ),
    # RPM layout.
    "/usr/share/bash-completion/completions/dcictl",
]

_COMPLETION_FILE = next((p for p in _CANDIDATES if os.path.isfile(p)), None)


def _get_content():
    with open(_COMPLETION_FILE) as f:
        return f.read()


@pytest.mark.skipif(_COMPLETION_FILE is None, reason="completion file not found")
def test_completion_file_exists():
    assert os.path.getsize(_COMPLETION_FILE) > 0


@pytest.mark.skipif(_COMPLETION_FILE is None, reason="completion file not found")
def test_completion_file_wires_dcictl():
    content = _get_content()

    # The shim must register the _python_argcomplete function for dcictl.
    assert "_python_argcomplete" in content
    assert "complete" in content
    assert "dcictl" in content
    assert "_ARGCOMPLETE=1" in content


@pytest.mark.skipif(_COMPLETION_FILE is None, reason="completion file not found")
def test_completion_file_has_no_hardcoded_commands():
    # The shim must only contain argcomplete boilerplate: candidates are
    # computed by re-running dcictl, so no subcommand or option name should
    # be hardcoded here.
    content = _get_content()

    for hardcoded in ("user-create", "job-list", "--dci-url", "team-list"):
        assert hardcoded not in content
