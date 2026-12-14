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

from dciclient.v1.api import event_permission
from dciclient.v1.utils import active_string, get_search_params


def list(context, args):
    params = get_search_params(args)
    return event_permission.list(context, **params)


def create(context, args):
    return event_permission.create(
        context, args.remoteci_id, args.event, state=active_string(args.state)
    )


def show(context, args):
    return event_permission.get(context, args.id)


def update(context, args):
    return event_permission.update(context, args.id, event=args.event)


def delete(context, args):
    return event_permission.delete(context, args.id)
