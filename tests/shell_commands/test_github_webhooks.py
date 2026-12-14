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


def test_create(runner):
    repository = runner.invoke(
        ["github-repository-create", "--repository-id", "1234", "--secret", "s3cr3t"]
    )["github_repository"]

    assert repository["repository_id"] == 1234
    assert repository["state"] == "active"
    assert "secret" not in repository


def test_create_inactive(runner):
    repository = runner.invoke(
        [
            "github-repository-create",
            "--repository-id",
            "1234",
            "--secret",
            "s3cr3t",
            "--no-active",
        ]
    )["github_repository"]

    assert repository["state"] == "inactive"


def test_list(runner):
    runner.invoke(
        ["github-repository-create", "--repository-id", "1234", "--secret", "s3cr3t"]
    )
    runner.invoke(
        ["github-repository-create", "--repository-id", "5678", "--secret", "s3cr3t"]
    )

    repositories = runner.invoke(["github-repository-list"])["github_repositories"]

    assert len(repositories) == 2
    assert sorted(r["repository_id"] for r in repositories) == [1234, 5678]
    assert all("secret" not in r for r in repositories)


def test_show(runner):
    repository = runner.invoke(
        ["github-repository-create", "--repository-id", "1234", "--secret", "s3cr3t"]
    )["github_repository"]

    result = runner.invoke(["github-repository-show", repository["id"]])

    assert result["github_repository"]["id"] == repository["id"]
    assert result["github_repository"]["repository_id"] == 1234
    assert "secret" not in result["github_repository"]


def test_update(runner):
    repository = runner.invoke(
        ["github-repository-create", "--repository-id", "1234", "--secret", "s3cr3t"]
    )["github_repository"]

    result = runner.invoke(
        ["github-repository-update", repository["id"], "--secret", "n3w", "--no-active"]
    )

    assert result["github_repository"]["id"] == repository["id"]
    assert result["github_repository"]["state"] == "inactive"
    assert "secret" not in result["github_repository"]


def test_delete(runner):
    repository = runner.invoke(
        ["github-repository-create", "--repository-id", "1234", "--secret", "s3cr3t"]
    )["github_repository"]

    result = runner.invoke_raw(["github-repository-delete", repository["id"]])
    assert result.status_code == 204

    result = runner.invoke_raw(["github-repository-show", repository["id"]])
    assert result.status_code == 404
