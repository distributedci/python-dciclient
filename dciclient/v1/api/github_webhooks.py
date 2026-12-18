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

REPOSITORY_RESOURCE = "github/webhooks/repositories"
ORGANIZATION_RESOURCE = "github/webhooks/organizations"


def create(context, name, organization_name, secret, state=None):
    return base.create(
        context,
        REPOSITORY_RESOURCE,
        name=name,
        organization_name=organization_name,
        secret=secret,
        state=state,
    )


def list(context, **kwargs):
    return base.list(context, REPOSITORY_RESOURCE, **kwargs)


def get(context, id, **kwargs):
    return base.get(context, REPOSITORY_RESOURCE, id=id, **kwargs)


def update(context, id, etag, secret=None, state=None):
    return base.update(
        context, REPOSITORY_RESOURCE, id=id, etag=etag, secret=secret, state=state
    )


def delete(context, id, etag):
    return base.delete(context, REPOSITORY_RESOURCE, id=id, etag=etag)


def create_organization(context, name, secret, state=None):
    return base.create(
        context, ORGANIZATION_RESOURCE, name=name, secret=secret, state=state
    )


def list_organizations(context, **kwargs):
    return base.list(context, ORGANIZATION_RESOURCE, **kwargs)


def get_organization(context, id, **kwargs):
    return base.get(context, ORGANIZATION_RESOURCE, id=id, **kwargs)


def update_organization(context, id, etag, secret=None, state=None):
    return base.update(
        context, ORGANIZATION_RESOURCE, id=id, etag=etag, secret=secret, state=state
    )


def delete_organization(context, id, etag):
    return base.delete(context, ORGANIZATION_RESOURCE, id=id, etag=etag)
