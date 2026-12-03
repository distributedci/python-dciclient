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
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.

import re
import sys

import requests


def _get_error_detail(response):
    try:
        payload = response.json()
    except (AttributeError, ValueError, TypeError):
        return None

    if not isinstance(payload, dict):
        return None

    string_types = (str, type(u""))
    for key in ("message", "detail", "error_description", "error"):
        detail = payload.get(key)
        if isinstance(detail, string_types):
            detail = detail.strip()
            if detail:
                return detail[:500]
    return None


def handle_http_error(response):
    """Print a friendly CLI error for a failed HTTP response or exception."""
    if isinstance(response, requests.HTTPError):
        response = response.response

    raise_for_status = getattr(response, "raise_for_status", None)
    if not callable(raise_for_status):
        return

    try:
        raise_for_status()
    except requests.HTTPError:
        status = response.status_code
        if status == 401:
            message = (
                "Authentication failed (HTTP 401). Check your DCI credentials "
                "and server URL."
            )
        elif status == 403:
            message = (
                "Access denied (HTTP 403). The account may not have "
                "permission to perform this operation."
            )
        else:
            reason = getattr(response, "reason", None)
            message = "DCI API request failed (HTTP %s" % status
            if reason:
                message += " %s" % reason
            message += ")."

        detail = _get_error_detail(response)
        if detail:
            detail = re.sub(r"[\x00-\x1f\x7f]+", " ", detail).strip()
            message += " %s" % detail

        sys.stderr.write(message + "\n")
        raise SystemExit(1)


def call_with_http_error_handling(function, *args, **kwargs):
    """Call a CLI operation and format any HTTPError it raises."""
    try:
        return function(*args, **kwargs)
    except requests.HTTPError as error:
        handle_http_error(error)
        raise
