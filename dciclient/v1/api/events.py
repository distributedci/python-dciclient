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

import json

from dciclient.v1.api import base

RESOURCE = "events"


def stream(context):
    """Open the events stream of the control server.

    Reserved to remoteci credentials. The response streams NDJSON lines,
    one JSON object per line. The stream stays open until the connection
    is closed by the server or by the caller.
    """
    uri = "%s/%s" % (context.dci_cs_api, RESOURCE)
    return context.session.get(uri, stream=True, timeout=base.HTTP_TIMEOUT)


def iter(context):
    """Iterate over the events of the stream, as JSON objects."""
    response = stream(context)
    response.raise_for_status()
    for line in response.iter_lines():
        if line:
            yield json.loads(line.decode("utf-8"))
