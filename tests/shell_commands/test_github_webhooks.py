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

import uuid


def test_create(runner):
    repository = runner.invoke(
        [
            "github-repository-create",
            "--name",
            "dci-control-server",
            "--organization-name",
            "distributedci",
            "--secret",
            "s3cr3t",
        ]
    )["github_repository"]

    assert repository["name"] == "dci-control-server"
    assert repository["organization_name"] == "distributedci"
    assert repository["state"] == "active"
    assert "secret" not in repository


def test_create_inactive(runner):
    repository = runner.invoke(
        [
            "github-repository-create",
            "--name",
            "dci-control-server",
            "--organization-name",
            "distributedci",
            "--secret",
            "s3cr3t",
            "--no-active",
        ]
    )["github_repository"]

    assert repository["state"] == "inactive"


def test_list(runner):
    runner.invoke(
        [
            "github-repository-create",
            "--name",
            "dci-control-server",
            "--organization-name",
            "distributedci",
            "--secret",
            "s3cr3t",
        ]
    )
    runner.invoke(
        [
            "github-repository-create",
            "--name",
            "python-dciclient",
            "--organization-name",
            "distributedci",
            "--secret",
            "s3cr3t",
        ]
    )

    repositories = runner.invoke(["github-repository-list"])["github_repositories"]

    assert len(repositories) == 2
    assert sorted(r["name"] for r in repositories) == [
        "dci-control-server",
        "python-dciclient",
    ]
    assert all("secret" not in r for r in repositories)


def test_show(runner):
    repository = runner.invoke(
        [
            "github-repository-create",
            "--name",
            "dci-control-server",
            "--organization-name",
            "distributedci",
            "--secret",
            "s3cr3t",
        ]
    )["github_repository"]

    result = runner.invoke(["github-repository-show", repository["id"]])

    assert result["github_repository"]["id"] == repository["id"]
    assert result["github_repository"]["name"] == "dci-control-server"
    assert "secret" not in result["github_repository"]


def test_update(runner):
    repository = runner.invoke(
        [
            "github-repository-create",
            "--name",
            "dci-control-server",
            "--organization-name",
            "distributedci",
            "--secret",
            "s3cr3t",
        ]
    )["github_repository"]

    result = runner.invoke(
        [
            "github-repository-update",
            repository["id"],
            "--etag",
            repository["etag"],
            "--secret",
            "n3w",
            "--no-active",
        ]
    )

    assert result["github_repository"]["id"] == repository["id"]
    assert result["github_repository"]["state"] == "inactive"
    assert "secret" not in result["github_repository"]


def test_nrt_update_with_stale_etag_fails(runner):
    repository = runner.invoke(
        [
            "github-repository-create",
            "--name",
            "dci-control-server",
            "--organization-name",
            "distributedci",
            "--secret",
            "s3cr3t",
        ]
    )["github_repository"]

    result = runner.invoke_raw(
        [
            "github-repository-update",
            repository["id"],
            "--etag",
            uuid.uuid4().hex,
            "--secret",
            "n3w",
        ]
    )

    assert result.status_code == 409


def test_delete(runner):
    repository = runner.invoke(
        [
            "github-repository-create",
            "--name",
            "dci-control-server",
            "--organization-name",
            "distributedci",
            "--secret",
            "s3cr3t",
        ]
    )["github_repository"]

    result = runner.invoke_raw(
        ["github-repository-delete", repository["id"], "--etag", repository["etag"]]
    )
    assert result.status_code == 204

    result = runner.invoke_raw(["github-repository-show", repository["id"]])
    assert result.status_code == 404


def test_create_organization(runner):
    organization = runner.invoke(
        [
            "github-organization-create",
            "--name",
            "distributedci",
            "--secret",
            "s3cr3t",
        ]
    )["github_organization"]

    assert organization["name"] == "distributedci"
    assert organization["state"] == "active"
    assert "secret" not in organization


def test_list_organizations(runner):
    runner.invoke(
        ["github-organization-create", "--name", "distributedci", "--secret", "s3cr3t"]
    )
    runner.invoke(
        ["github-organization-create", "--name", "redhat-cip", "--secret", "s3cr3t"]
    )

    organizations = runner.invoke(["github-organization-list"])["github_organizations"]

    assert len(organizations) == 2
    assert sorted(o["name"] for o in organizations) == ["distributedci", "redhat-cip"]
    assert all("secret" not in o for o in organizations)


def test_show_organization(runner):
    organization = runner.invoke(
        ["github-organization-create", "--name", "distributedci", "--secret", "s3cr3t"]
    )["github_organization"]

    result = runner.invoke(["github-organization-show", organization["id"]])

    assert result["github_organization"]["id"] == organization["id"]
    assert result["github_organization"]["name"] == "distributedci"
    assert "secret" not in result["github_organization"]


def test_update_organization(runner):
    organization = runner.invoke(
        ["github-organization-create", "--name", "distributedci", "--secret", "s3cr3t"]
    )["github_organization"]

    result = runner.invoke(
        [
            "github-organization-update",
            organization["id"],
            "--etag",
            organization["etag"],
            "--secret",
            "n3w",
            "--no-active",
        ]
    )

    assert result["github_organization"]["id"] == organization["id"]
    assert result["github_organization"]["state"] == "inactive"
    assert "secret" not in result["github_organization"]


def test_delete_organization(runner):
    organization = runner.invoke(
        ["github-organization-create", "--name", "distributedci", "--secret", "s3cr3t"]
    )["github_organization"]

    result = runner.invoke_raw(
        [
            "github-organization-delete",
            organization["id"],
            "--etag",
            organization["etag"],
        ]
    )
    assert result.status_code == 204

    result = runner.invoke_raw(["github-organization-show", organization["id"]])
    assert result.status_code == 404
