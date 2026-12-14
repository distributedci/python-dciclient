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

from dciclient.v1.api import github_webhooks
from dciclient.v1.utils import active_string, get_search_params


def list(context, args):
    params = get_search_params(args)
    return github_webhooks.list(context, **params)


def create(context, args):
    return github_webhooks.create(
        context, args.repository_id, args.secret, state=active_string(args.state)
    )


def show(context, args):
    return github_webhooks.get(context, args.id)


def update(context, args):
    return github_webhooks.update(
        context, args.id, secret=args.secret, state=active_string(args.state)
    )


def delete(context, args):
    return github_webhooks.delete(context, args.id)
