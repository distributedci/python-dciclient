# -*- encoding: utf-8 -*-
#
# Copyright 2026 Red Hat, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.

import mock
import pytest
import requests

from dciclient.v1.api import base
from dciclient.v1.api import events


def test_stream_opens_a_streaming_request():
    context = mock.Mock()
    context.dci_cs_api = "http://localhost/api/v1"

    events.stream(context)

    context.session.get.assert_called_once_with(
        "http://localhost/api/v1/events", stream=True, timeout=base.HTTP_TIMEOUT
    )


def test_iter_parses_ndjson_lines():
    context = mock.Mock()
    response = mock.Mock()
    context.session.get.return_value = response
    response.iter_lines.return_value = iter([
        b'{"event": "heartbeat", "timestamp": "2026-12-14T12:00:00+00:00", "data": {}}',
        b"",
        b'{"event": "topic.t1.component.created", "timestamp": "t", "data": {"component": {"id": "c1"}}}',
    ])

    result = list(events.iter(context))

    assert result == [
        {"event": "heartbeat", "timestamp": "2026-12-14T12:00:00+00:00", "data": {}},
        {
            "event": "topic.t1.component.created",
            "timestamp": "t",
            "data": {"component": {"id": "c1"}},
        },
    ]


def test_iter_raises_on_http_error():
    context = mock.Mock()
    response = mock.Mock()
    context.session.get.return_value = response
    response.raise_for_status.side_effect = requests.HTTPError("401")

    with pytest.raises(requests.HTTPError):
        list(events.iter(context))
