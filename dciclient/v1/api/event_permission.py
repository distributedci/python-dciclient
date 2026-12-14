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

from dciclient.v1.api import base

RESOURCE = "event_permissions"


def create(context, remoteci_id, event, state=None):
    return base.create(
        context, RESOURCE, remoteci_id=remoteci_id, event=event, state=state
    )


def list(context, **kwargs):
    return base.list(context, RESOURCE, **kwargs)


def get(context, id, **kwargs):
    return base.get(context, RESOURCE, id=id, **kwargs)


def update(context, id, event=None):
    # event permissions do not use ETag nor If-Match
    return base.update(context, RESOURCE, id=id, etag=None, event=event)


def delete(context, id):
    # event permissions do not use ETag nor If-Match
    return base.delete(context, RESOURCE, id=id)
