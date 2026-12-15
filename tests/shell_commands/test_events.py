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

from dciclient.v1.shell_commands import events


def test_stream_prints_lines(capsys):
    context = mock.Mock()
    args = mock.Mock()
    response = mock.Mock()
    response.iter_lines.return_value = iter([
        b'{"event": "heartbeat", "timestamp": "t", "data": {}}',
        b"",
        b'{"event": "topic.t1.component.created", "timestamp": "t", "data": {}}',
    ])

    with mock.patch.object(events, "events") as api:
        api.stream.return_value = response
        result = events.stream(context, args)

    assert result is None
    captured = capsys.readouterr()
    assert captured.out == (
        '{"event": "heartbeat", "timestamp": "t", "data": {}}\n'
        '{"event": "topic.t1.component.created", "timestamp": "t", "data": {}}\n'
    )


def test_stream_stops_on_keyboard_interrupt(capsys):
    context = mock.Mock()
    args = mock.Mock()
    response = mock.Mock()

    def interrupted():
        raise KeyboardInterrupt()
        yield  # pragma: no cover

    response.iter_lines.return_value = interrupted()

    with mock.patch.object(events, "events") as api:
        api.stream.return_value = response
        result = events.stream(context, args)

    assert result is None
