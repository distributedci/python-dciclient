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

from dciclient.v1.api import events


def stream(context, args):
    """Print the events of the stream until interrupted (Ctrl-C)."""
    response = events.stream(context)
    response.raise_for_status()
    try:
        for line in response.iter_lines():
            if line:
                print(line.decode("utf-8"), flush=True)
    except KeyboardInterrupt:
        pass
    return None
