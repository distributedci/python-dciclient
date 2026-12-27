# -*- encoding: utf-8 -*-
#
# Copyright 2015-2016 Red Hat, Inc.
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

from dciclient.v1.api import file as dci_file
from dciclient.v1.api import job
from dciclient.v1.utils import active_string, get_search_params, get_es_search_params
from dciclient.v1.shell_commands.http_errors import handle_http_error


def list(context, args):
    params = get_search_params(args)
    params["embed"] = "topic,remoteci,team"
    return job.list(context, **params)


def search(context, args):
    params = get_es_search_params(args)
    return job.search(context, **params)


def show(context, args):
    return job.get(context, id=args.id)


def delete(context, args):
    return job.delete(context, id=args.id, etag=args.etag)


def update(context, args):
    params = {
        k: getattr(args, k)
        for k in [
            "comment",
            "status",
            "state",
            "tags",
            "status_reason",
            "configuration",
            "name",
            "url",
        ]
    }

    job_info = job.get(context, args.id)
    handle_http_error(job_info)
    params["etag"] = job_info.json()["job"]["etag"]
    params["state"] = active_string(params["state"])
    return job.update(context, id=args.id, **params)


def list_results(context, args):
    params = {k: getattr(args, k) for k in ["sort", "limit", "offset", "id"]}
    return job.list_results(context, **params)


def output(context, args):
    result = job.list_jobstates(context, id=args.id, sort="created_at")
    handle_http_error(result)
    jobstates = result.json()["jobstates"]

    res = []
    for js in jobstates:
        f_l = job.list_files(
            context, id=args.id, where="jobstate_id:" + js["id"], sort="created_at"
        )
        handle_http_error(f_l)
        for f in f_l.json()["files"]:
            content = dci_file.content(context, id=f["id"])
            handle_http_error(content)
            res.append(content.text)
    return res


def list_tests(context, args):
    params = get_search_params(args)
    params["id"] = args.id
    return job.list_tests(context, **params)


def file_upload(context, args):
    params = {
        k: getattr(args, k)
        for k in ["job_id", "name", "file_path", "jobstate_id", "mime"]
    }
    return dci_file.create_with_stream(context, **params)


def file_download(context, args):
    params = {k: getattr(args, k) for k in ["id", "file_id", "target"]}
    # api.file.download() intentionally returns None (it streams the file
    # to `target`); do not "fix" this to return the response, otherwise
    # shell.print_response would fall back to print(response.text) and
    # dump the downloaded binary on stdout.
    return dci_file.download(context, **params)


def file_list(context, args):
    params = get_search_params(args)
    params["id"] = args.id
    return job.list_files(context, **params)


def add_kv(context, args):
    return job.add_kv(context, args.id, args.key, args.value)


def delete_kv(context, args):
    return job.delete_kv(context, args.id, args.key)
