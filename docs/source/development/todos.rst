.. _development-todos:

Todos
=====

This section contains all planned features or ideas that can or should be
implemented in the future. The features are grouped into the three following
lists:

1) Improvements and changes to the existing code or to existing features.

2) Planned features where no substantial work has been done yet or concepts
   still need to be developed.

3) Ideas and nice-to-have features that could be considered in the longer term.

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

Bugs and issues should not be tracked here but in the `main git repository
<https://172.22.212.80/kadi/kadi>`__ instead.

Improvements
------------

- ``[API]`` Implement more batch operations where necessary (e.g. deleting
  multiple files) in a preferably RESTful way

- ``[API]`` Implement more ways to parametrize the content that is returned by
  endpoints where necessary

- ``[API]`` Implement filtering of lists on the server side combined with
  the current pagination (instead of fetching all data and filtering using
  JavaScript)

- ``[API]`` Allow API access for third party applications using OAuth2 (and
  possibly other grant types as well)

- ``[API]`` Continue developing the API Library, found in a `separate git
  repository <https://172.22.212.80/kadi/kadi-api>`__

  * Clean up and document the code, give users better error messages, etc.
  * Implement all missing endpoints
  * Possibly provide a CLI to allow easier interfacing with other languages

- ``[Architecture]`` ``[Plugins]`` Move more specific or optional functionality
  into plugins

  * This should also be considered for every system/features that can be
    swapped out with a plugin
  * Possibly provide a meta package containing all first-party plugins that
    should be publicly accessible

- ``[Authorization]`` Remove the current way global access permissions are
  handled (e.g. by setting the visibility of a resource), but perhaps provide
  some alternative way to make resources public (e.g. for public demo
  resources)

- ``[Authorization]`` Improve access management

  * Make roles configurable if necessary (when considering only *rwx*
    permissions, then static roles make more sense, if at all)
  * Ability to assign fine-grained permissions in addition to roles
  * Easier way to grant access to sub-resources (e.g. records inside
    collections)

- ``[Deployment]`` Caching of expensive operations (e.g frequent and complex
  database queries) using an actual caching system, combined with the current
  simple memoization

- ``[Docs]`` Incomplete/missing chapters in the documentation

  * Development: Testing and plugin development
  * Installation: Configuration values and administration beyond installing the
    application (e.g. backups, upgrading, ...)
  * API reference: Extracting all necessary docstrings once those have been
    written
  * HTTP API: General usage, formats, common responses (e.g. for insufficient
    permissions) and extracting all necessary docstrings once those have been
    written

- ``[Files]`` ``[Plugins]`` More generic storage functionalities

  * Ability to integrate other storage systems and data sources as plugins and
    simultaneously using multiple storage backends transparently

- ``[Metadata]`` ``[Search]`` Improved metadata schema and tooling

  * More flexibility might be needed, e.g. leveraging the full potential of
    JSON with nested objects and lists
  * Keys and values need to be in a preferably consistent format to be able to
    compare values, searching for specific keys or values (e.g. value ranges),
    etc. (a first step here has been done already by allowing units for values,
    however those are arbitrary again and subject to inconsistencies)
  * Different aspects of the application (internal representation,
    export/interoperability, publishing, different disciplines, etc.) will most
    likely require different schemas with ways to convert to and from them

- ``[Other]`` Revised revision system (audit trails)

  * Improve the current revision system to make it less error prone, possibly
    by creating revisions explicitly
  * Improve the current revision system so every database change (including
    more complex relationships) can be tracked if necessary
  * Possibly extend the current system to allow for actual file revisions as
    well
  * For resource where revisions are not strictly necessary (or there is no
    legal requirement) allow users to manually trigger revisions or tag
    specific versions

- ``[Other]`` Improve the current testing infrastructure

  * Add more fixtures and mocks of all necessary systems to make writing future
    tests as easy as possible
  * Focus on integration and system tests of the backend, which should also
    help in identifying tightly coupled code
  * In the future, further things that could be tested are: frontend code, CLI,
    (data or schema) migrations, UI (testing different browsers via browser
    automation)

- ``[Plugins]`` Improve the current plugin system

  * Implement more hooks for plugins to extend or override core functionality,
    including templates, database models, tasks, etc.
  * Add a way to configure installed plugins similar to the main application

- ``[Search]`` ``[Metadata]`` Improve the current search system

  * Make the current search more customizable, as much as the database/metadata
    schema allows (combining search terms conditionally, excluding search
    terms, searching specific fields)
  * Make use of customizable Elasticsearch mappings to allow for more
    flexibility

- ``[UI]`` Improve the way forms are generated and handled

  * Both static and dynamic forms (i.e. server- and client-rendered) should be
    generated in a more consistent way if possible
  * For improved usability, forms could also be additionally validated on the
    client-side

- ``[UI]`` ``[Plugins]`` Improve the file preview in the web interface

  * Ideas for additional preview types: Markdown, Jupyter notebook, text data
    (generic text data and tabular data), audio/video
  * Preview types should be configurable (e.g. specifying the max preview size
    of a text file)
  * For some formats, care needs to be taken to not expose users to XSS attacks
  * Each preview should probably be implemented as a plugin

Planned features
----------------

- ``[Architecture]`` Decentralized peer-to-peer infrastructure

  * Connecting multiple application instances (e.g. by using some
    central registry) to allow for easier collaborating and transparent data
    exchange
  * Centralized *Appstore* to easily provide or install user-provided tools
  * Possibly something similar for plugins as well (*Extension Registry*)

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
    (e.g. unix users and permissions enhanced with ACLs)
  * Provide an API to query files and their basic metadata as well as their
    access permissions from the high-level layer, while also still being able
    to use it to upload files and edit metadata
  * Provide a way to access metadata stored in the database from the low-level
    layer and still use the same authorization mechanism as for files if
    possible, while also being able to create new metadata directly on the
    low-level layer
  * This will probably also require assessing the current roles of the
    resources again:

    + Users and groups would require a mapping to their respective low-level
      counterparts (the current groups might not even be necessary anymore, but
      could be seen more like roles instead), with users needing a way to
      authenticate (e.g. via password or SSH keys)
    + Collections would require a mapping to the respective directory structure
      and would need the ability to be nested (while ideally still allowing for
      additional metadata like descriptions)
    + Records might be required to be limited to one file each instead of being
      able to store shared metadata, depending on how the low-level access of
      the metadata can be implemented

- ``[Files]`` Custom MIME type registry

  * Either globally or configurable by users
  * Either based on file extensions and/or magic numbers

- ``[Other]`` Localization

  * Preparing all string in the code (backend/frontend code, templates,
    libraries) for translating
  * Adapting time and date formats based on the user's locale/timezone
  * Actually translating all strings while making sure the UI does not break

- ``[Other]`` Quality management/peer review system for resources

  * Manually using user ratings or comments and letting users set the review
    status
  * Basic quality control should be automated in some way if possible

- ``[Plugins]`` Provide a project template for easier development of plugins

- ``[Publishing]`` Ability to publish data

  * Registering published datasets with a persistent identifier (e.g. a  DOI)
    and versioning changes to such datasets
  * Allow users to at least set embargos on their publications, possibly other
    authorization mechanisms as well
  * Ability to clearly indicate authorship (could also be partially automated
    by associating users with workflows etc.)
  * Ability to set arbitrary licenses for data (e.g. creative commons, open
    source licenses)
  * Could make use of an existing system designed for long-term storage and
    just provide a custom view on top of that

- ``[Workflow]`` Integrate user-provided tools

  * General types of tools that should be integrated: analysis, visualization
    and transformation tools
  * Tools need to run inside a sandbox environment (possibly on another device
    than the application) while still being able to access all required input
    data and create new output data, connected to the respective input

- ``[Workflow]`` Integrate user-specific workflows

  * Ability to define workflows using the web interface to make use of
    user-provided tools, interface with devices, etc. in an automated manner
  * Running the workflow using an external workflow engine
  * Reporting the result of each step back to the web application for
    reproducibility, debugging purposes, etc. while also being able to adjust
    steps or take additional notes along the way

- ``[Workflow]`` Develop a generic interface to be able to directly use devices
  like laboratory equipment

Ideas
-----

- ``[Architecture]`` Split some modules into independent microservices, each
  providing an HTTP API and using a single authorization service (and possibly
  other shared services)

- ``[Authentication]`` Integrate third-party services for authentication or
  other things (ORCID, GitHub, etc.)

- ``[Authorization]`` Temporary access links for specific resources, giving
  external users access (with configurable duration and the possibility of
  revoking them)

- ``[Files]`` Implement a custom, more powerful frontend for uploading files
  through the web interface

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

- ``[UI]`` Various quality of life changes for improved/more efficient
  usability

  * More templates (similar to the extra metadata templates)
  * More autocomplete functionality/suggestions (similar to tags)
  * More help texts inside the application itself
  * Instead of being able to create records or collections, each new workflow
    could start with a collection as base resource
