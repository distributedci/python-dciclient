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

"""Resolve resource names into ids before dispatching a dcictl command.

Every id parameter of dcictl is polymorphic: it accepts either the id
of a resource (a UUID) or its unique name. UUID shaped values are
passed through untouched so the previous behavior is fully preserved,
any other value is looked up through the list API of the control
server and replaced by the id of the unique resource carrying that
name. Name lookups are case insensitive.

Jobs, jobstates and event permissions have no name and keep their
id-only behavior. Components are also id-only: the server /components
list endpoint is scoped by product/topic with no super-admin bypass,
so a global name lookup cannot work client-side.
"""

import difflib
import re
import sys

from dciclient.v1.api import base
from dciclient.v1.shell_commands.http_errors import handle_http_error

UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)


def is_uuid(value):
    """Return True when value is shaped like a resource id."""
    return bool(UUID_RE.match(value))


# resource -> (list endpoint, JSON list key, plural used in messages)
RESOURCES = {
    "team": ("teams", "teams", "teams"),
    "topic": ("topics", "topics", "topics"),
    "product": ("products", "products", "products"),
    "pipeline": ("pipelines", "pipelines", "pipelines"),
    "remoteci": ("remotecis", "remotecis", "remotecis"),
    "feeder": ("feeders", "feeders", "feeders"),
    "user": ("users", "users", "users"),
    "github-repository": (
        "github/webhooks/repositories",
        "github_repositories",
        "github repositories",
    ),
    "github-organization": (
        "github/webhooks/organizations",
        "github_organizations",
        "github organizations",
    ),
}

# Command prefixes whose positional `id` argument refers to the
# matching resource. Commands not covered here (components, jobs,
# jobstates, event permissions and the file-* commands) keep their
# id-only behavior.
ID_PREFIXES = (
    ("team-", "team"),
    ("topic-", "topic"),
    ("product-", "product"),
    ("pipeline-", "pipeline"),
    ("remoteci-", "remoteci"),
    ("feeder-", "feeder"),
    ("user-", "user"),
    ("github-repository-", "github-repository"),
    ("github-organization-", "github-organization"),
)

# Commands whose positional `id` argument refers to a resource that
# does not follow the command prefix.
ID_OVERRIDES = {
    # component-list takes a topic id through its --topic-id option
    # (declared with dest="id").
    "component-list": "topic",
}

# Command line options (namespace attributes) mapped to a resource.
OPTION_ATTRS = {
    "team_id": "team",
    "topic_id": "topic",
    "next_topic_id": "topic",
    "product_id": "product",
    "remoteci_id": "remoteci",
    "user_id": "user",
    "pipeline_id": "pipeline",
}

# --file-id can only be resolved by name when the command also carries
# the id of the parent resource scoping the files. Files cannot be
# listed globally, so file-show, file-content and file-delete keep
# their id-only behavior.
FILE_SCOPES = {
    # command -> (parent resource, subresource, JSON list key)
    "component-file-show": ("components", "files", "component_files"),
    "component-file-download": ("components", "files", "component_files"),
    "component-file-delete": ("components", "files", "component_files"),
    "job-download-file": ("jobs", "files", "files"),
}


def primary_resource(command):
    """Return the resource the positional id of a command refers to."""
    resource = ID_OVERRIDES.get(command)
    if resource is not None:
        return resource
    for prefix, resource in ID_PREFIXES:
        if command.startswith(prefix):
            return resource
    return None


def close_matches(value, names, count=3):
    """Return the names close enough to `value` to be suggested."""
    return difflib.get_close_matches(value, names, n=count, cutoff=0.6)


def _list_by_name(context, endpoint, key, value, **kwargs):
    response = base.list(context, endpoint, where="name:%s" % value, **kwargs)
    handle_http_error(response)
    # The server treats a trailing '*' as a substring wildcard, so a
    # value like 'prod*' could match 'prod-v1'. Only keep exact
    # (case-insensitive) name matches so a wildcard-ish input never
    # resolves to a different resource.
    rows = response.json().get(key, [])
    return [r for r in rows if (r.get("name") or "").lower() == value.lower()]


def _suggest(context, endpoint, key, value, **kwargs):
    """Best effort list of names close to `value`."""
    try:
        response = base.list(
            context, endpoint, where="name:%s*" % value[:3], **kwargs
        )
        names = [item.get("name") for item in response.json().get(key, [])]
        return close_matches(value, [name for name in names if name])
    except Exception:  # suggestions must never mask the real error
        return []


def _exit_no_match(resource, value, suggestions):
    message = "dcictl: no %s named '%s'" % (resource, value)
    if suggestions:
        message += "\nDid you mean: %s?" % ", ".join(
            "'%s'" % suggestion for suggestion in suggestions
        )
    sys.stderr.write(message + "\n")
    sys.exit(1)


def _exit_ambiguous(plural, value, matches):
    lines = [
        "dcictl: '%s' is ambiguous, %d %s match:" % (value, len(matches), plural)
    ]
    for match in matches:
        lines.append("  %s (%s)" % (match.get("name"), match.get("id")))
    sys.stderr.write("\n".join(lines) + "\n")
    sys.exit(1)


def _resolve_name(context, resource, value):
    """Return the id of the unique `resource` named `value`."""
    endpoint, key, plural = RESOURCES[resource]
    matches = _list_by_name(context, endpoint, key, value)
    if len(matches) == 1:
        return matches[0]["id"]
    if not matches:
        suggestions = _suggest(context, endpoint, key, value)
        _exit_no_match(resource, value, suggestions)
    _exit_ambiguous(plural, value, matches)


def _resolve_scoped_file(context, command, args, value):
    """Return the id of the unique file named `value`."""
    parent_resource, subresource, key = FILE_SCOPES[command]
    kwargs = {"id": getattr(args, "id", None), "subresource": subresource}
    matches = _list_by_name(context, parent_resource, key, value, **kwargs)
    if len(matches) == 1:
        return matches[0]["id"]
    if not matches:
        suggestions = _suggest(context, parent_resource, key, value, **kwargs)
        _exit_no_match("file", value, suggestions)
    _exit_ambiguous("files", value, matches)


def resolve(context, args):
    """Replace name values by the matching resource ids, in place."""
    command = getattr(args, "command", None)
    if command is None:
        return args

    resource = primary_resource(command)
    value = getattr(args, "id", None)
    if resource is not None and value is not None and not is_uuid(value):
        setattr(args, "id", _resolve_name(context, resource, value))

    for attr, resource in OPTION_ATTRS.items():
        value = getattr(args, attr, None)
        if value is not None and not is_uuid(value):
            setattr(args, attr, _resolve_name(context, resource, value))

    value = getattr(args, "file_id", None)
    if command in FILE_SCOPES and value is not None and not is_uuid(value):
        args.file_id = _resolve_scoped_file(context, command, args, value)

    return args
