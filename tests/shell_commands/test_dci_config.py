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

from pytest import raises

from dciclient.v1.shell_commands.cli import parse_arguments


CREDS = (
    "DCI_LOGIN: foo\n"
    "DCI_PASSWORD: bar\n"
    "DCI_CS_URL: https://api.distributed-ci.io\n"
)


def test_config_from_environment(tmp_path):
    config = tmp_path / "dci_credentials.yml"
    config.write_text(CREDS)

    args = parse_arguments(["user-list"], {"DCI_CONFIG": str(config)})

    assert args.dci_login == "foo"
    assert args.dci_password == "bar"
    assert args.dci_cs_url == "https://api.distributed-ci.io"


def test_config_from_flag(tmp_path):
    config = tmp_path / "dci_credentials.yml"
    config.write_text(CREDS)

    args = parse_arguments(["--dci-config", str(config), "user-list"], {})

    assert args.dci_login == "foo"
    assert args.dci_password == "bar"


def test_flag_takes_precedence_over_environment_path(tmp_path):
    first = tmp_path / "first.yml"
    first.write_text("DCI_LOGIN: first\n")
    second = tmp_path / "second.yml"
    second.write_text("DCI_LOGIN: second\n")

    args = parse_arguments(
        ["--dci-config", str(second), "user-list"], {"DCI_CONFIG": str(first)}
    )

    assert args.dci_login == "second"


def test_environment_takes_precedence_over_config(tmp_path):
    config = tmp_path / "dci_credentials.yml"
    config.write_text(CREDS)

    args = parse_arguments(
        ["user-list"], {"DCI_CONFIG": str(config), "DCI_LOGIN": "baz"}
    )

    assert args.dci_login == "baz"


def test_cli_option_takes_precedence_over_config(tmp_path):
    config = tmp_path / "dci_credentials.yml"
    config.write_text(CREDS)

    args = parse_arguments(
        ["--dci-login", "qux", "user-list"], {"DCI_CONFIG": str(config)}
    )

    assert args.dci_login == "qux"


def test_scalar_values_are_converted_to_strings(tmp_path):
    config = tmp_path / "dci_credentials.yml"
    config.write_text("DCI_CLIENT_ID: 424242\n")

    args = parse_arguments(["user-list"], {"DCI_CONFIG": str(config)})

    assert args.dci_client_id == "424242"


def test_sso_values_from_config(tmp_path):
    config = tmp_path / "dci_credentials.yml"
    config.write_text("SSO_TOKEN: xyz\n")

    args = parse_arguments(["user-list"], {"DCI_CONFIG": str(config)})

    assert args.sso_token == "xyz"


def test_empty_config(tmp_path):
    config = tmp_path / "dci_credentials.yml"
    config.write_text("")

    args = parse_arguments(["user-list"], {"DCI_CONFIG": str(config)})

    assert args.dci_login is None


def test_config_with_tilde_path(tmp_path, monkeypatch):
    config = tmp_path / "dci_credentials.yml"
    config.write_text(CREDS)
    monkeypatch.setenv("HOME", str(tmp_path))

    args = parse_arguments(
        ["user-list"], {"DCI_CONFIG": "~/dci_credentials.yml"}
    )

    assert args.dci_login == "foo"


def test_missing_config(tmp_path):
    with raises(Exception):
        parse_arguments(["user-list"], {"DCI_CONFIG": str(tmp_path / "nope.yml")})


def test_config_not_a_mapping(tmp_path):
    config = tmp_path / "dci_credentials.yml"
    config.write_text("- a\n- b\n")

    with raises(Exception):
        parse_arguments(["user-list"], {"DCI_CONFIG": str(config)})


def test_invalid_yaml(tmp_path):
    config = tmp_path / "dci_credentials.yml"
    config.write_text("DCI_LOGIN: [unclosed\n")

    with raises(Exception):
        parse_arguments(["user-list"], {"DCI_CONFIG": str(config)})
