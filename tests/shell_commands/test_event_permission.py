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


def test_create(runner, team_id):
    remoteci = runner.invoke(["remoteci-create", "--name", "rci", "--team-id", team_id])[
        "remoteci"
    ]
    permission = runner.invoke(
        ["event-permission-create", "--remoteci-id", remoteci["id"], "--event", "topic.#"]
    )["event_permission"]

    assert permission["remoteci_id"] == remoteci["id"]
    assert permission["event"] == "topic.#"
    assert permission["state"] == "active"


def test_create_inactive(runner, team_id):
    remoteci = runner.invoke(["remoteci-create", "--name", "rci", "--team-id", team_id])[
        "remoteci"
    ]
    permission = runner.invoke(
        [
            "event-permission-create",
            "--remoteci-id",
            remoteci["id"],
            "--event",
            "topic.#",
            "--no-active",
        ]
    )["event_permission"]

    assert permission["state"] == "inactive"


def test_list(runner, team_id):
    remoteci = runner.invoke(["remoteci-create", "--name", "rci", "--team-id", team_id])[
        "remoteci"
    ]
    runner.invoke(
        ["event-permission-create", "--remoteci-id", remoteci["id"], "--event", "topic.#"]
    )
    runner.invoke(
        [
            "event-permission-create",
            "--remoteci-id",
            remoteci["id"],
            "--event",
            "github.distributedci.example.#",
        ]
    )

    permissions = runner.invoke(["event-permission-list"])["event_permissions"]

    assert len(permissions) == 2
    assert sorted(p["event"] for p in permissions) == [
        "github.distributedci.example.#",
        "topic.#",
    ]


def test_show(runner, team_id):
    remoteci = runner.invoke(["remoteci-create", "--name", "rci", "--team-id", team_id])[
        "remoteci"
    ]
    permission = runner.invoke(
        ["event-permission-create", "--remoteci-id", remoteci["id"], "--event", "topic.#"]
    )["event_permission"]

    result = runner.invoke(["event-permission-show", permission["id"]])

    assert result["event_permission"]["id"] == permission["id"]
    assert result["event_permission"]["event"] == "topic.#"


def test_update(runner, team_id):
    remoteci = runner.invoke(["remoteci-create", "--name", "rci", "--team-id", team_id])[
        "remoteci"
    ]
    permission = runner.invoke(
        ["event-permission-create", "--remoteci-id", remoteci["id"], "--event", "topic.#"]
    )["event_permission"]

    result = runner.invoke(
        ["event-permission-update", permission["id"], "--event", "github.*.*.*"]
    )

    assert result["event_permission"]["id"] == permission["id"]
    assert result["event_permission"]["event"] == "github.*.*.*"


def test_delete(runner, team_id):
    remoteci = runner.invoke(["remoteci-create", "--name", "rci", "--team-id", team_id])[
        "remoteci"
    ]
    permission = runner.invoke(
        ["event-permission-create", "--remoteci-id", remoteci["id"], "--event", "topic.#"]
    )["event_permission"]

    result = runner.invoke_raw(["event-permission-delete", permission["id"]])
    assert result.status_code == 204

    result = runner.invoke_raw(["event-permission-show", permission["id"]])
    assert result.status_code == 404


def test_create_denied_for_regular_user(runner_user, team_user_id):
    result = runner_user.invoke_raw(
        [
            "event-permission-create",
            "--remoteci-id",
            "8b3a998e-4e6f-4a1d-9f6e-8b3a998e4e6f",
            "--event",
            "topic.#",
        ]
    )
    assert result.status_code == 401
