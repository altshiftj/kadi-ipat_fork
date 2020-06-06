.. _development-todos:

Todos
=====

This section contains all planned features or ideas that could or should be
implemented in the future. The features are grouped into the three following
lists:

1) Improvements and changes to the existing code or to existing features.

2) Planned features where no substantial work has been done yet or concepts
   still need to be developed.

3) Ideas and nice-to-have features/improvements to the general code base that
   could be considered in the longer term.

All items belong to one or more different topics:

- ``[API]`` Features related to the HTTP API
- ``[Architecture]`` Features related to general structural changes to the code
  architecture
- ``[Authentication]`` Features related to user authentication
- ``[Authorization]`` Features related to access management for the different
  resources, mainly for data and metadata
- ``[Deployment]`` Features that mostly become relevant once the application is
  deployed into a production environment and especially once a stable version
  of the application has been released
- ``[Docs]`` Improvements to this or other documentation
- ``[Files]`` Features related to the handling of data
- ``[Metadata]`` Features related to the handling of metadata
- ``[Other]`` Other features that do not have their own category (yet)
- ``[Plugins]`` Features related to the development of the plugin
  infrastructure itself or features that might be suitable to be developed as
  plugins
- ``[Publishing]`` Features related to the publishing of datasets
- ``[Search]`` Features related to the search functionality for the different
  resources, mainly for data and metadata
- ``[UI]`` Features related to the user interface, currently mostly focused on
  the web interface
- ``[Workflow]`` Features related to automated workflows for using different
  kinds of (possibly user-provided) data analysis, visualization and
  transformation tools

The items are currently sorted alphabetically by their first topic, not
necessarily by priority or implementation complexity. Note that some items
require bigger changes that might affect how some other features function as
well (e.g. the ability for low-level data access or integrating user-provided
tools and workflows). Furthermore, some items might relate to features that are
developed in a separate code base until those are big enough to warrant their
own lists/documentation.

Improvements
------------

- ``[API]`` Implement more batch operations where necessary (e.g. deleting
  multiple files) in a preferably RESTful way

- ``[API]`` Implement more ways to parametrize the content that is returned by
  endpoints where necessary

- ``[API]`` Implement filtering of lists on the server side combined with
  the current dynamic pagination for all endpoints returning collections of
  resources (instead of fetching all data and filtering using JavaScript, which
  can become very slow for a larger amount of resources)

- ``[API]`` Allow API access for third party applications using OAuth2 (and
  possibly other grant types as well)

- ``[Authentication]`` ``[Plugins]`` More generic authentication system

  * Ability to integrate other authentication systems as plugins
  * Each authentication provider should handle its login, logout,
    templates/forms and possibly registration or additional endpoints (e.g.
    resetting a local user's password, email confirmation related things)
    completely by themselves, instead of the application (including providing
    suitable identity models)
  * The current generic user model probably needs to be adapted as well

- ``[Authorization]`` Remove the current way global access permissions are
  handled (e.g. by setting the visibility of a resource), but perhaps provide
  some alternative way to make resources public (e.g. for public demo
  resources)

- ``[Authorization]`` Improved access management

  * Make roles configurable if necessary (when considering only *rwx*
    permissions, static roles probably make more sense)
  * Ability to assign fine-grained permissions in addition to roles
  * Easier way to grant access to sub-resources (e.g. records inside
    collections, nested collections, ...)

- ``[Deployment]`` Caching of expensive operations (e.g frequent and complex
  database queries or complete view functions) using an actual caching system

- ``[Docs]`` Incomplete/missing chapters in the documentation

  * Installation: Installation under different systems/environments,
    explanation of all configuration values and administration beyond simply
    installing the application (including the CLI and other provided tooling),
    especially for production environments (e.g. basic security considerations,
    possible backup strategies, ...)
  * Development: Developing tests and plugins, other general topics
  * API reference: Extracting all necessary docstrings once those have been
    written for backend and possibly also frontend code (maybe using JSDoc
    which can also be integrated with Sphinx)
  * HTTP API: General usage, formats, common responses (e.g. for insufficient
    permissions) and extracting all necessary docstrings once those have been
    written

- ``[Files]`` More powerful quota system

  * Ability to set quotas (at least for locally stored files) per user or
    group, possibly based on some user attributes/affiliations or maybe tied to
    the system roles

- ``[Files]`` ``[Plugins]`` More generic storage functionalities

  * Ability to integrate other storage backends/systems as plugins (e.g.
    putting a file on some cloud storage or an external repository after it has
    been uploaded) and simultaneously using multiple such storage backends
    transparently
  * Ability to also simply link to files using an URL or path
  * The current file models and the generic storage provider probably need to
    be revised again to allow for more flexibility
  * Additionally, the ability to make use other protocols for uploading files
    (e.g. GridFTP)

- ``[Metadata]`` Improved metadata schema and tooling

  * The schema should be kept generic, while still making sure different
    disciplines (with initial focus on materials science) can work with it
    efficiently
  * Different aspects of the application (internal representation,
    export/interoperability, publishing, different disciplines, etc.) will most
    likely require different schemas with ways to convert between them

- ``[Metadata]`` Improved extra record metadata schema and templating

  * Allow for more value types (e.g. OS independent paths, tables, etc.)
  * Allow to use a metadata template directly as a "value" of a nested metadata
    entry
  * Allow the sharing of metadate templates with other users and groups
  * Allow to set predefined selections/restricting the possible values of keys,
    values, units etc. in templates
  * Allow to "highlight" some entries, appearing differently/more prominently
    e.g. on the record overview page
  * Provide a better overview over metadata entries while editing or viewing
    them (e.g. jumping from the tree and editor view of an entry back and
    forth, collapsing single or all nested entries, filtering entries by key,
    etc.)

- ``[Other]`` Revised revision system

  * Allow every database change to be tracked if necessary (including more
    complex relationships)
  * Possibly extend the current system to allow for actual file revisions as
    well
  * Add the ability for a user to tag a revision
  * Add the ability to directly view an old version of a resource and possibly
    to also restore from that version

- ``[Other]`` Improved testing infrastructure

  * Add more fixtures and mocks of all necessary systems to make writing future
    tests as easy as possible
  * Focus on integration and system tests of the backend, which should also
    help in identifying tightly coupled code
  * In the future, further things that could be tested are: frontend code, CLI,
    (data or schema) migrations, UI (testing different browsers via browser
    automation), different installation environments

- ``[Other]`` Improved logging configuration

  * Provide a central config file to configure logging levels, formats, files
    etc. (at least for all systems directly used in the application)
  * Provide a separate log file for security-related events (e.g. failed user
    authentication), which can then also be used to automatically block IP
    addresses that show malicious behavior

- ``[Other]`` Allow for a more strict content security policy

  * This would require rewriting/restructuring different aspects of the
    frontend assets pipeline, the assets themselves and also templates

- ``[Other]`` ``[API]`` ``[Plugins]`` Improved export functionality of data and
  metadata for interoperability and archiving

  * Provide more ways to export and/or package data and metadata, e.g. OAI-PMH
    interfaces, Bagit, Frictionless Data, etc.
  * Most of these export providers could be good candidates to be developed as
    plugins

- ``[Other]`` Performance improvements for database access (aside from caching
  strategies), especially mitigating the slowness of the ORM for larger queries

- ``[Plugins]`` Improved plugin system

  * Implement more hooks for plugins to extend or override core functionality,
    including templates, custom frontend assets, static files (especially using
    a uniform caching), database models, tasks, CLI commands, etc.
  * Add a way to configure installed plugins similar to the main application
    configuration

- ``[Search]`` ``[Metadata]`` Improved search system

  * Make the current search more customizable, as much as the database/metadata
    schema and the search mappings allow (combining search terms conditionally,
    excluding search terms, searching specific fields and field types)
  * Possibly allow searching multiple indices at once in a unified search
    interface

- ``[UI]`` Improved form generation and handling

  * Form fields should be generated in a more consistent and generic way if
    possible, including (dynamic) custom fields
  * For improved usability, forms could also be additionally validated on the
    client-side

- ``[UI]`` ``[Plugins]`` Improved file preview in the web interface

  * Ideas for additional preview types: Markdown, Jupyter notebook, tabular
    data (e.g. csv), audio/video
  * Preview types should be configurable (e.g. specifying the max preview size
    of a text file) and probably need to be mapped to user-provided MIME types
    as well (e.g. to distinguish markdown files from normal text files)
  * For some formats, care needs to be taken to not expose users to XSS attacks
  * Each preview should probably be implemented as a plugin providing suitable
    frontend and/or backend components needed for the preview

- ``[UI]`` Improved index page and homepage

  * Provide more easily digestible information and eye catchers on the index
    page and possibly other pages, like screenshots, videos, slideshows, etc.
  * Give logged in users a better overview about current updates as well as
    suggested resources
  * Provide some kind of step-by-step guide to get started more easily

Planned features
----------------

- ``[Architecture]`` Decentralized peer-to-peer infrastructure

  * Connecting multiple application instances (e.g. by using some central
    registry) to allow for easier collaborating and transparent data exchange

- ``[Architecture]`` ``[Plugins]`` Appstore for tools and possibly plugins

  * Centralized "Appstore" for users to easily and directly provide tools for
    direct use or use inside a workflow
  * Possibly something similar for plugins as well ("Extension Registry"),
    which could even be installed on a per-user basis if somehow feasible

- ``[Architecture]`` ``[Plugins]`` Provide a meta package containing all
  (publicly accessible) first-party plugins

  * This especially would make sense once more features have been implemented
    as plugins or split from the current core functionality

- ``[Authorization]`` User affiliations

  * Either configurable by users or set automatically depending on the
    authentication mechanism (e.g. LDAP or Shibboleth)
  * Configurable mapping of affiliations and attributes to specific permissions
    or roles/groups

- ``[Authorization]`` Access requests

  * Give users the ability to request access to resources
  * Would require making the basic metadata of a resource publicly accessible,
    which should be configurable per resource

- ``[Authorization]`` ``[Files]`` ``[Metadata]`` Low-level data/metadata access
  and authorization

  * Allow low-level access to data using low-level authorization mechanisms
    (e.g. unix user and group permissions enhanced with ACLs)
  * Provide an API to query files and their basic metadata as well as their
    access permissions from the high-level layer, while also still being able
    to use it to upload files and edit metadata
  * Provide a way to access metadata stored in the database from the low-level
    layer and still use the same authorization mechanism as for files if
    possible, while also being able to create new metadata directly on the
    low-level layer
  * This will probably also require assessing the current roles of the
    resources again:

    + Users and groups would need to correspond to their respective low-level
      counterparts (the current groups might not even be necessary anymore, but
      could be seen more like roles instead), with users needing a way to
      authenticate (e.g. via password or SSH keys)
    + Collections should correspond to the respective directory while ideally
      still allowing for additional metadata
    + Records might be required to be limited to one file each instead of being
      able to store shared metadata, depending on how the low-level access of
      the metadata can be implemented

- ``[Deployment]`` Package the application for use in PyPI, once a first stable
  version should be released

  * Add some custom build steps for building the package to reduce manual
    setup after installation (e.g. prebuilding assets and translations)
  * Add utility scripts and corresponding documentation to establish a
    well-defined release process
  * Use a well-defined versioning scheme like semantic versioning and include
    changelogs of important changes and fixes

- ``[Files]`` Custom data type/MIME type registry

  * A central place to register well-known MIME types, either based on file
    extensions and/or magic numbers
  * Either globally or configurable by users

- ``[Files]`` Use streaming to package and send files of a record to a client
  on the fly, without needing to store the data temporarily

- ``[Other]`` ``[Plugins]`` Improved internationalization and localization

  * Unify translations of frontend and backend
  * Preparing all missing strings in the code for translating
  * Actually translating all strings while making sure the UI does not break
  * Allow for plugins to specifiy their own translations
  * Possibly allow translations for generic metadata entries

- ``[Other]`` Quality management/peer review system for resources

  * Manually using user ratings or comments and letting users set the review
    status
  * Basic quality control should be automated in some way if possible

- ``[Other]`` Add project views

  * Project views can simply be logical groupings of different resources
    (users, groups, records, ...), allowing easier resource organization and
    management

- ``[Other]`` Make use a linter and code formatter for frontend-code as well
  and make it part of the pre-commit hooks

- ``[Plugins]`` Provide a project template for easier development of plugins

- ``[Publishing]`` Ability to publish data

  * Registering published datasets with a persistent identifier (e.g. a DOI)
    and versioning changes to such datasets
  * Allow users to at least set embargos on their publications, possibly other
    authorization mechanisms as well
  * Enrich landing pages of public, published datasets with structured, linked
    data (e.g. using JSON-LD)
  * Ability to clearly indicate authorship (could also be partially automated
    by associating users with workflows etc.)
  * Ability to set arbitrary licenses for data (e.g. creative commons, open
    source licenses)
  * Could make use of an existing system designed for long-term storage (as
    well as for registering a DOI etc.) and just provide a custom view on top
    of that

- ``[UI]`` Quality of life changes for improved/more efficient usability

  * More templates (e.g. for whole records, not just the extra metadata)
  * More autocomplete functionality/suggestions wherever possible (e.g. similar
    to tags)
  * More batch operations
  * More help texts inside the application itself
  * Better navigation and organization of settings/menus/etc.
  * Using a recommender system could help with some of the above steps or be
    used to suggest similar resources

- ``[Workflow]`` Integrate user-provided tools

  * Tools need to be able to access all required input data and create new
    output data connected to the respective input through an API (e.g. the
    current HTTP API, automatically using a short lived access token with
    minimal amount of required scopes)
  * Tools need to run inside some container for security and also portability
    reasons for tools requiring some specific environments or dependencies
    (e.g. using Docker, where each tool can be defined with suitable
    Dockerfiles residing on some container image registry and communicate with
    other systems or containers through the network or share data using
    volumes)
  * Tools could either offer their own (HTTP-)API, making their direct
    invocation and data exchange possible, or indirectly through some kind of
    manager like for the automated workflows
  * The required metadata for each tool needs to be specifiable by the user who
    provides it, either directly or indirectly through the API of the tool

- ``[Workflow]`` Integrate user-specific workflows

  * Ability to define workflows using the web interface to make use of
    user-provided tools, interface with devices, etc. in an automated manner
  * Running the workflow using an external workflow manager/engine through a
    suitable API, who also takes care of possibly running tools on different
    (HPC-)systems, also offering the ability to query the status/results of
    each step (and possibly offer user interactions)

- ``[Workflow]`` Develop a generic interface to be able to integrate different
  devices like laboratory equipment

Ideas
-----

- ``[Architecture]`` Split some modules into independent microservices, each
  providing an HTTP API and using a single authorization service (and possibly
  other shared services)

- ``[Authentication]`` Integrate third-party services for authentication or
  simply linking to third party accounts (ORCID, GitHub, etc.)

- ``[Authentication]`` Provide the ability for administrators to manually
  activate user accounts

- ``[Authorization]`` Temporary access links for specific resources, giving
  external users access (with configurable duration and the possibility of
  revoking them)

- ``[Files]`` Implement a custom, more powerful frontend for uploading files
  through the web interface

  * Support for more stable and resumable uploads
  * Support for parallel uploads

- ``[Other]`` Following users/subscribing to resources (integrated into the
  existing notification system)

- ``[Other]`` Builtin messaging functionality (integrated into the existing
  notification system)

- ``[Other]`` ``[Plugins]`` Split the code base into general functionality
  (Kadi) and more specific functionality (Kadi4X)

- ``[Other]`` Real time updates for notifications using WebSockets or some
  similar technology

- ``[Other]`` Offline access

  * Provide a local/offline version of the application with synchronization
    mechanisms once connection is established again (e.g. in laboratories
    without internet or even network access)

- ``[Other]`` Type hinting

  * Start to use type hints consistently across all backend code
  * Use some static type checker tool like mypy

- ``[Other]`` Improved installation process

  * Many steps necessary for installation (both for development and production
    environments) could be automated using scripts or even better a setup
    wizard, prompting for input where necessary
  * At least for development, a simple Dockerfile could be provided to quickly
    get an installation up and running

- ``[Other]`` Ability to save resource as drafts

  * This could then also allow the following for e.g. records: Whenever a new
    record is created, each change to its metadata (and possibly files as well)
    will be saved/updated automatically as a draft, the user can then choose
    when to "finalize" the creation process

- ``[Other]`` Implement a mechanism for limiting request rates

  * Could be implemented using an existing library like Flask-Limiter, but will
    require extensive testing and configuration
  * This might also require an additional, fast caching system as backend to
    store request information (e.g. memcached or redis)

- ``[Other]`` Live editing of files

  * Aside from file previews, some file types could be edited directly using
    the web interface
  * This will require suitable frontend editors as well as backend components
    to save any changes to a file
  * File revisions should probably be implemented before that

- ``[Other]`` Implement a todo list usable on all pages, allowing each user to
  write down personal notes

- ``[Other]`` Give users the ability to customize/personalize different
  settings and layouts of the application

- ``[Other]`` Allow users to set timestamped notes/observations to records and
  possibly other resources, additionally to the existing metadata

- ``[Other]`` Allow permanently deleting/purging resources in the "trash"

  * This can happen either manually or after a set amount of days
  * This will require making more use of cascades (either on the ORM or the
    database level) to automatically remove any references to a deleted
    resource, but might also include some manual steps for removing any
    leftover roles/permissions
  * Files of records should probably still be deleted after a set amount of
    days either way

- ``[Other]`` Make use of a tool (e.g. something similar to black) running as a
  pre-commit hook to automatically fix common code style formatting issues

- ``[Other]`` ``[Plugins]`` Allow custom record types

  * The current record model is very generic, more specific record types (e.g.
    for generic data or discipline-specific data, software or even devices)
    could offer more specific first class metadata
  * The current record model can be used as a base record, containing all
    generic metadata and things like files, links, relations, etc.
  * Each record type could be implemented as part of one or multiple plugins

- ``[Search]`` Index text-based data or other data displaying text (e.g. PDFs)
  for searching

- ``[UI]`` Decouple frontend code from backend code

  * Instead of server-side rendering, everything could be done on the
    client-side while only interacting with the server through the HTTP API
  * This could then also be implemented as a single-page application (SPA)

- ``[UI]`` Optimized UI for smaller displays

- ``[UI]`` Android and iOS apps

  * At the start, this could simply be a native wrapper of the existing web
    interface

- ``[UI]`` Support for older browsers not supporting ES6

  * Would at least require transpiling all frontend code (in- and outside of
    templates)

- ``[UI]`` Provide an administrator view to manage/configure different aspects
  of the application directly from the frontend

- ``[UI]`` Provide a complete visualization of linked and related resources
