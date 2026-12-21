# python-dciclient

The `python-dciclient` project provides both the python bindings and a CLI to the [DCI Control Server](https://github.com/redhat-cip/dci-control-server)

## Installation

### On RHEL/CentOS/Rocky

The team behind the project offers repositories for Red Hat/CentOS:

- `yum -y install https://packages.distributed-ci.io/dci-release.el7.noarch.rpm`

Then simply run `yum install python2-dciclient` for Python 2 or `yum install python3-dciclient` for Python 3.

As mentioned above, the package provides two things:

- The CLI: a `dcictl` command is provided. For more details `dcictl --help`.
- The API: a python module one can use to interact with a control server (`dciclient.v1.api.*`)

### On MacOS/other platforms from pypi

1. Create a `venv`, run: `$ python3 -m venv myvenv`
    - alternatively you may use other tools: `virtualenv`, `pipenv`, etc.
2. Activate `myvenv`: `$ source myvenv/bin/activate`
3. Install the package: `(myvenv) $ pip install dciclient`
    - installing directly from git is currently not supported out-of-the-box.
4. test


## Credentials

Admitting one has valid credentials to use the DCI Control Server platform, there are two way to specify those informations while using dcictl:

- A dcirc file:

A file where the necessary credentials are stored. This file needs then to be sourced before using `dcictl`. Example:

```
export DCI_LOGIN=foo
export DCI_PASSWORD=bar
export DCI_CS_URL=https://api.distributed-ci.io
```

or using the API secret method:

```
export DCI_CLIENT_ID=<client_type>/<client_id>
export DCI_API_SECRET=<api_secret>
export DCI_CS_URL=https://api.distributed-ci.io
```

Where `client_type` can currently be `remoteci` or `feeder`

Which will allow the user to run the command: `dcictl team-list`

- At the command line level:

One can pass those informations on the CLI level. Example: `dcictl --dci-login jdoe --dci-password jdoe --dci-cs-url 'https://api.distributed-ci.io' team-list`
or `dcictl --dci-client-id <client_type>/<client_id> --dci-api-secret <api_secret> --dci-cs-url 'https://api.distributed-ci.io' team-list`

Where `client_type` can currently be `remoteci` or `feeder`

For RemoteCIs or Feeders please use the API Secret to authenticate.

## Bash completion

The `dcictl` command ships a bash completion script based on
[argcomplete](https://pypi.org/project/argcomplete/). Completion
requires bash 4.4 or later: the registration uses
`complete -o nosort`, which bash < 4.4 does not support. Older
enterprise distributions such as EL7 ship bash 4.2, which is not
supported, and completion will not register there.

## List of available commands

Run `dcictl --help` command to see the list of the available commands

```
Commands:
  component-create             Create a component.
  component-delete             Delete a component.
  component-file-delete        Delete a component file.
  component-file-download      Retrieve a component file.
  component-file-list          List files attached to a component.
  component-file-show          Show a component file.
  component-file-upload        Attach a file to a component.
  component-list               List all components.
  component-show               Show a component.
  component-update             Update a component.
  download-pull-secret         Download pull secret associated with a topic.
  event-permission-create      Create an event permission.
  event-permission-delete      Delete an event permission.
  event-permission-list        List all event permissions.
  event-permission-show        Show an event permission.
  event-permission-update      Update an event permission.
  events                       Stream events from the control server (stop with Ctrl-C).
  feeder-create                Create a feeder.
  feeder-delete                Delete a feeder.
  feeder-list                  List all feeders.
  feeder-reset-api-secret      Reset api secret for a feeder.
  feeder-show                  Show a feeder.
  feeder-update                Update a feeder.
  file-content                 Show content of a file.
  file-delete                  Delete a file.
  file-list                    List all files.
  file-show                    Show a file.
  github-organization-create     Register a github organization.
  github-organization-delete     Delete a github organization.
  github-organization-list       List all github organizations.
  github-organization-show       Show a github organization.
  github-organization-update     Update a github organization.
  github-repository-create     Register a github repository.
  github-repository-delete     Delete a github repository.
  github-repository-list       List all github repositories.
  github-repository-show       Show a github repository.
  github-repository-update     Update a github repository.
  job-add-key-value            Job add key/value.
  job-delete                   Delete a job.
  job-delete-key-value         Job delete key/value.
  job-download-file            Retrieve a job file.
  job-list                     List all jobs.
  job-list-file                List files attached to a job.
  job-output                   Show the job output.
  job-results                  List all job results.
  job-search                   Search for jobs.
  job-show                     Show a job.
  job-update                   Update a job.
  job-upload-file              Attach a file to a job.
  jobstate-create              Create a jobstate.
  jobstate-show                Show a jobstate.
  pipeline-create              Create a new pipeline.
  pipeline-delete              Delete a pipeline.
  pipeline-list                List all pipelines.
  pipeline-show                Show a pipeline.
  pipeline-show-jobs           Show jobs of a pipeline.
  pipeline-update              Update a pipeline.
  product-attach-team          Attach team to a product.
  product-create               Create a product.
  product-delete               Delete a product.
  product-detach-team          Detach team from a product.
  product-list                 List all products.
  product-list-teams           List all teams attached to a product.
  product-show                 Show a product.
  product-update               Update a product.
  purge                        Purge soft-deleted resources.
  remoteci-attach-user         Attach a user to a remoteci.
  remoteci-create              Create a remoteci.
  remoteci-delete              Delete a remoteci.
  remoteci-get-data            Retrieve data field from a remoteci.
  remoteci-list                List all remotecis.
  remoteci-list-user           List users attached to a remoteci.
  remoteci-reset-api-secret    Reset a remoteci api secret.
  remoteci-show                Show a remoteci.
  remoteci-unattach-user       Unattach a user from a remoteci.
  remoteci-update              Update a remoteci.
  team-create                  Create a team.
  team-delete                  Delete a team.
  team-list                    List all teams.
  team-show                    Show a team.
  team-update                  Update a team.
  topic-create                 Create a topic.
  topic-delete                 Delete a topic.
  topic-list                   List all topics.
  topic-show                   Show a topic.
  topic-update                 Update a topic.
  user-create                  Create a user.
  user-delete                  Delete a user.
  user-list                    List all users.
  user-show                    Show a user.
  user-update                  Update a user.
```

## Using names instead of ids

Most of the `dcictl` commands accept either the id (a UUID) or the
unique name of a resource wherever an id is expected, both for the
positional `id` argument and for the `--*-id` options (`--team-id`,
`--topic-id`, `--product-id`, `--next-topic-id`, `--remoteci-id`,
`--user-id`). The resolution works as follows:

- a value shaped like a UUID is sent to the server as is, exactly as
  before;
- any other value is looked up by name (case insensitive) through the
  API of the control server and replaced by the id of the matching
  resource;
- if no resource carries that name, `dcictl` exits with a non-zero
  status and prints an error on stderr, suggesting close names when
  some are found (`Did you mean: ...?`);
- if several resources share the name, `dcictl` exits with a non-zero
  status and lists the matching resources as `name (id)`.

Examples:

```ShellSession
$ dcictl team-show myteam
$ dcictl user-show admin
$ dcictl topic-create --name osp --product-id myproduct
$ dcictl remoteci-attach-user myremoteci --user-id admin
```

Exceptions, by design:

- jobs, jobstates and event permissions have no name: their commands
  (`job-*`, `jobstate-*`, `event-permission-*`) keep their id-only
  positional argument. The `--remoteci-id` option of
  `event-permission-create` does resolve names.
- components are id-only as well: the `/components` list endpoint of
  the control server is scoped by product/topic with no super-admin
  bypass, so a global name lookup cannot work client-side. All
  `component-*` commands keep their id-only positional argument; the
  `--topic-id` option of `component-list` and `component-create` does
  resolve topic names.
- files cannot be listed globally: `file-show`, `file-content` and
  `file-delete` keep their id-only behavior. The `--file-id` option of
  `component-file-show`, `component-file-download`,
  `component-file-delete` and `job-download-file` resolves names, given
  the id of the parent resource scoping the lookup.

The `download-pull-secret` command already takes a topic name through
its `--topic` option. The name lookup relies on the `where` filter of
the API, so names containing a comma cannot be resolved.

## dci-vault

If you want to store secrets in your YAML configuration files
(settings or inventories), you can use the `dci-vault` command to do
so. The various agents will then decrypt the secrets
transparently. For example:

```ShellSession
$ source dcirc.sh
$ echo -n 42 | dci-vault encrypt_string --stdin-name answer
Reading plaintext input from stdin. (ctrl-d to end input)
answer: !vault |
          $ANSIBLE_VAULT;1.1;AES256
          36373332616633313866333234303166616237613332316534393834663934663463353433363464
          6363626133323036383939633566383139373636633533390a316363393437653663363538343730
          65333862633131353030353137636236663036656264393638353464343138623664323731613331
          6466636637393865380a336365633465633037623935633866366562373732356635343361353334
          3732
Encryption successful
```

`dci-vault` is a thin layer on top of `ansible-vault` so all the
sub-commands of `ansible-vault` are available.

## dci-rhel-latest-kernel-version

The dci-rhel-latest-kernel-version is a utility command to easily get the
latest kernel available for the RHEL product.

```ShellSession
$ source dcirc.sh
$ dci-rhel-latest-kernel-version --topic RHEL-not-existing
topic RHEL-not-existing not found

- available topics:
RHEL-9.2
RHEL-9.1
RHEL-8.7
RHEL-8.6
RHEL-8.5
RHEL-9.0
RHEL-8.4
RHEL-8.0
RHEL-8.1
RHEL-7.6
RHEL-7.7
RHEL-8.3
RHEL-8.2
RHEL-7.8
RHEL-7.9
RHEL-7-nightly
RHEL-7-milestone
$ dci-rhel-latest-kernel-version --topic-list
available topics:
RHEL-9.2
RHEL-9.1
RHEL-9.0
RHEL-8.7
RHEL-8.6
RHEL-8.5
RHEL-8.4
RHEL-8.3
RHEL-8.2
RHEL-8.1
RHEL-8.0
RHEL-7.9
$ dci-rhel-latest-kernel-version --topic RHEL-9.2
5.14.0-160.el9
```

## dci-create-component

To create a component, you can use the `dci-create-component`
utility. For example, to create the `ga` component called `My product` with version `1.0` on the `OCP-4.11` topic, use it like that:

```ShellSession
$ source dcirc.sh
$ dci-create-component OCP-4.11 "My Product" 1.0 ga
```

## dci-find-latest-component

`dci-find-latest-component` allows to find the latest component for a
product. For example to find the latest GA OCP component on the most
recent topic, you can do it like this:

```ShellSession
$ source dcirc.sh
$ dci-find-latest-component --tags build:ga OpenShift ocp
```

To lookup the latest GA OCP component for a specific topic for example
OCP-4.11, you can do it like this:

```ShellSession
$ source dcirc.sh
$ dci-find-latest-component --topic OCP-4.11 --tags build:ga OpenShift ocp
```

## dci-diff-jobs

`dci-diff-jobs` allows to compare the components of 2 jobs:

```ShellSession
$ source dcirc.sh
$ dci-diff-jobs --job_id_1 9e3f3a4f-74c5-4bce-9c45-450b27006bed --job_id_2 b55fb5d6-3f01-44ce-9034-26a53e086137
+-----------------------+--------------------------------------+--------------------------------------+
|       component       | 9e3f3a4f-74c5-4bce-9c45-450b27006bed | b55fb5d6-3f01-44ce-9034-26a53e086137 |
+-----------------------+--------------------------------------+--------------------------------------+
|          ocp          |                4.9.50                |                4.8.52                |
| redhat-operator-index |                 v4.9                 |                 v4.8                 |
+-----------------------+--------------------------------------+--------------------------------------+
```

or their tags:

```ShellSession
$ source dcirc.sh
$ dci-diff-jobs --tags --job_id_1 9e3f3a4f-74c5-4bce-9c45-450b27006bed --job_id_2 b55fb5d6-3f01-44ce-9034-26a53e086137
+--------------------------------------+--------------------------------------+
| 9e3f3a4f-74c5-4bce-9c45-450b27006bed | b55fb5d6-3f01-44ce-9034-26a53e086137 |
+--------------------------------------+--------------------------------------+
|       pipeline-id:8nodes.8225        |              Not found               |
|          inventory:cluster6          |              Not found               |
|         pipeline:install-4.9         |              Not found               |
|           cluster:cluster6           |              Not found               |
|              Not found               |       pipeline-id:8nodes.8239        |
|              Not found               |          inventory:cluster4          |
|              Not found               |         pipeline:install-4.8         |
|              Not found               |           cluster:cluster4           |
+--------------------------------------+--------------------------------------+
```

If the `--job_id_1` is not specified, the last job in success status is searched.

If the `--job_id_2` is not specified, a job is searched with the same
name, remoteci, topic, configuration and url than the job 1.

## dci-create-job

To create a job without running a DCI agent, you can use the `dci-create-job` utility. It is useful if you want to associate a CI job that is not a DCI job.

```ShellSession
$ source dcirc.sh
$ dci-create-job --topic OCP-4.14 --remoteci my-remoteci --name jenkins-job --comment "my comment"  --comp 'OpenShift 4.14.10' --tag my-tag --key-value key=42 --data '{"jenkins_url": "https://jenkins.corp.com/job/name/42"}'
```

## License

Apache 2.0

## Author Information

Distributed-CI Team <distributed-ci@redhat.com>
