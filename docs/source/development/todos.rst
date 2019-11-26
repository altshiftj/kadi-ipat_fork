.. _development-todos:

Todos
=====

This section is mainly comprised of multiple lists:

1) Improvements and changes to the existing code or to existing features.

2) Planned features where no substantial work has been done yet or concepts
   still need to be developed.

3) Ideas that could be implemented in the future as well as nice to have
   features.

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

- ``[API]`` Implement scopes (related to specific actions or resources) to
  restrict the permissions of access tokens

- ``[API]`` Implement more batch operations where necessary (like e.g. deleting
  multiple files) in a preferably RESTful way

- ``[API]`` Implement more ways to parametrize the content that is returned by
  endpoints where necessary

- ``[API]`` Implement filtering of lists on the server side combined with
  the current pagination (instead of fetching all data and filtering using
  JavaScript)

- ``[API]`` Allow API access for other applications and possibly other grant
  types as well (e.g. using OAuth2)

- ``[API]`` Continue developing the API Library, found in a `separate git
  repository <https://172.22.212.80/kadi/kadi-api>`__

  * Clean up and document the code, give users better error messages, etc.
  * Implement all missing endpoints
  * Provide a CLI to allow easier interfacing with other languages

- ``[Authorization]`` Remove the ability to set global access permissions by
  e.g. setting the appropriate visibility of a resource, but perhaps provide
  some alternative way to make some resources public (e.g. for the demo
  resources)

- ``[Authorization]`` Improve access management

  * Make roles configurable (if sensible, when considering only *rwx*
    permissions static roles make more sense, if at all)
  * Ability to assign fine-grained permissions in addition to roles
  * Easier way to grant access to sub-resources (i.e. collections)

- ``[Deployment]`` Caching of expensive operations (e.g frequent and complex
  database queries) using an actual caching system (combined with the current
  simple memoization)

- ``[Docs]`` Incomplete/missing chapters in the documentation

  * Development: General topics (e.g. DB migrations), collaborating (including
    git workflows), testing (testing environment, writing tests) and eventuelly
    plugin development
  * Installation: Configuration values and administration beyond installing the
    application, upgrading previous installations
  * HTTP API and API reference: Extracting all necessary docstrings once those
    have been written

- ``[Docs]`` ``[Plugins]`` Information and help pages on the web interface
  itself

  * Improve the help page/user guide with more details, the HTTP API (or at
    least a link to this documentation) and examples and make it more flexible
    so optional features provided through plugins can extend it with their
    respective documentation as well
  * Improve the general information/about pages to make them more
    self-contained

- ``[Files]`` ``[Plugins]`` More generic storage functionalities

  * Ability to integrate other storage systems and data sources and work on
    multiple such systems transparently
  * Custom storage systems would also be a good candidate for plugins

- ``[Metadata]`` ``[Search]`` Improved metadata schema and tooling

  * More flexibility might be needed, e.g. leveraging the full potential of
    JSON with nested objects (similar to namespaces in Infiles for Pace3D) and
    lists (at least)
  * Keys and values need to be in a consistent format to be able to compare
    values, searching for specific keys or values (e.g. value ranges), etc. (a
    first step here has been done already by allowing units for values, however
    those are arbitrary again and subject to inconsistencies)
  * Different aspects of the application (internal representation,
    export/interoperability, publishing, different disciplines, etc.) will most
    likely require different schemas, possibly with ways to convert between
    them

- ``[Other]`` Revised revision system (audit trails)

  * Improve the current revision system so *every* database change (including
    more complex relationships) can be tracked if necessary
  * Extend the system to allow for file revisions as well
  * For resource where revisions are not strictly necessary (or there is no
    legal requirement) allow users to manually trigger revisions/tag specific
    versions

- ``[Other]`` Code documentation

  * Docstrings for all packages, modules, classes, functions and wherever
    else necessary
  * Simple explanatory comments in the code where necessary

- ``[Other]`` Write more tests

  * Focus on integration and system tests (which should also help in
    identifying tightly coupled code), mocking all systems for which it makes
    sense
  * Automate the tests with continuous integration tools
  * Additional test to consider: CLI, (data or schema) migrations, frontend
    code, UI (testing different browsers via browser automation)

- ``[Plugins]`` Improve the current plugin system

  * Implement hooks for plugins to extend or override core functionality,
    templates, database models, etc. by extending the current plugin engine or
    replace it with something more powerful

- ``[UI]`` Improve the way forms are generated and handled

  * Both static and dynamic forms (e.g. for custom metadata) should be
    generated in a more consistent way if possible
  * For improved usability, forms should also be validated on the client side

Planned features
----------------

- ``[Architecture]`` Decentralized peer-to-peer infrastructure

  * Connecting multiple instances of the applications (e.g. by using some
    central registry) to allow easier collaborating and transparent data
    exchange
  * Centralized *Appstore* to easily provide or install user-provided tools
  * Possibly something similar for plugins as well (*Extension Registry*)

- ``[Architecture]`` ``[Plugins]`` Develop more specific/optional functionality
  or features that could have multiple underlying systems as plugins instead
  (e.g. different storage backends, interfacing with third-party systems, etc.)

- ``[Authentication]`` Integrate single sign-on and federated identity
  (allowing authentication of accounts from other identity providers) into the
  current authentication infrastructure using Shibboleth (using the official
  service provider running inside Apache)

- ``[Authorization]`` User affiliations/attributes

  * Either configurable or set automatically depending on the authentication
    mechanism (e.g. LDAP or Shibboleth)
  * Mapping of affiliations and attributes to specific permissions or
    roles/groups (also configurable)

- ``[Authorization]`` Access requests

  * Give users the ability to request access to resources
  * Would require making the basic metadata of a resource publicly accessible
  * Owners of resources could choose if access requests should be possible

- ``[Authorization]`` ``[Files]`` ``[Metadata]`` Low-level data and metadata
  access and authorization

  * Allow low-level access to data using low-level authorization mechanisms
    using normal unix users and permissions enhanced with ACLs
  * Provide an API to query files and their basic metadata as well as their
    access permissions from the high-level layer, while also still being able
    to upload files in the high-level layer
  * Provide a way to access metadata stored in the database from the low-level
    layer and still use the same authorization mechanism as for files if
    possible, while also being able to create new metadata directly on the
    low-level layer
  * This will probably require assessing the current roles of the resources
    again:

    + Users and groups would require a mapping to their respective low-level
      counterparts (the current groups might not even be necessary anymore, but
      could be seen more like roles instead), with users needing a way to
      authenticate (e.g. via password or SSH keys)
    + Collections would require a mapping to the respective directory structure
      and would need the ability to be nested (while ideally still allowing for
      additional metadata like descriptions)
    + Records might be required to be limited to one file each instead of being
      able to store shared metadata (which might be a bit confusing anyway),
      depending on how the low-level access of the metadata will be implemented

- ``[Deployment]`` ``[Docs]`` Open source the application and package it for
  use in PyPI

  * All implemented features should be in a stable state and contain tests
    where necessary
  * Institute specific things should be removed or at least made configurable
    (or be moved inside a plugin)
  * A suitable, permissive license needs to be specified (Apache, MIT, etc.)
  * Everything should be properly documented, a service like Read the Docs
    could then also be used to host and automatically update the documentation

- ``[Deployment]`` Figure out a good way to perform data migrations in tandem
  with schema migrations for the database if this becomes necessary

- ``[Files]`` Custom MIME type/file type registry (based on file extensions
  and/or magic numbers)

- ``[Other]`` Localization

  * Preparing all code (backend/frontend code, templates, libraries) for
    translating strings
  * Actually translating all strings while making sure the UI does not break
  * Adapting time and date formats based on the user's locale/timezone

- ``[Other]`` Quality management/peer review system for resources

  * Manually using user ratings and comments
  * Basic quality control should be automated in some way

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

- ``[Workflow]`` Integrate user-provided tools

  * General types of tools that should be integrated: analysis, visualization
    and transformation tools
  * Tools need to run inside a sandbox environment while still being able to
    access all required input data and create new output data, connected to the
    respective input

- ``[Workflow]`` Develop a generic interface to be able to directly use devices
  like laboratory equipment

- ``[Workflow]`` Integrate an existing workflow engine

  * Ability to define workflows using the web interface to make use of
    user-provided tools, interface with devices, etc. in an automated manner
  * Logging each step for reproducibility, debugging purposes, etc. while
    also being to adjust steps or take additional notes along the way

Ideas
-----

- ``[Architecture]`` Split some modules into independent microservices, each
  providing an HTTP API and using a single authorization service (and possibly
  other shared services)

- ``[Authentication]`` Integrate third-party authentication (e.g. ORCID,
  GitHub, etc.)

- ``[Authorization]`` Temporary access links for specific resources (with
  configurable duration)

- ``[Deployment]`` Integrate an error monitoring system (e.g. Sentry)

- ``[Files]`` Implement a custom frontend for uploading files through the web
  interface

  * Implement better ways to support parallel and pausable/resumable uploads
  * Probably requires a separate model for uploads instead of just
    distinguishing files with some state attribute (which should be cleaner
    anyway)

- ``[Other]`` Following users/subscribing to resources (integrated into the
  existing notification system)

- ``[Other]`` Builtin messaging functionality (integrated into the existing
  notification system)

- ``[Other]`` Split the code base into general functionality (Kadi) and more
  specific functionality (e.g. Kadi4Mat)

- ``[Other]`` Instead of being able to create records or collections, each
  'workflow' starts with a collection as base resource

- ``[Other]`` Real time updates for e.g. notifications using WebSockets or some
  equivalent technology

- ``[Other]`` Simple integration of third-party services like (e.g. ORCID,
  GitHub, etc.) by letting users at least link to their existing accounts,
  repositories

- ``[Other]`` Clean up the migration scripts before the application reaches
  a stable version since the schema will probably change significantly again

- ``[Other]`` Offline access

  * Provide local/offline access to the application with synchronization
    mechanisms once connection is established again (e.g. in laboratories
    without internet access)

- ``[Search]`` Index text-based data or other data displaying text (e.g. PDFs)
  for searching

- ``[UI]`` Decouple frontend code from backend code

  * Instead of server-side rendering, everything could be done on the client
    side while only interacting with the server through the HTTP API
  * This could also be implemented as a single-page application (SPA) using
    more appropriate/modern frontend tooling

- ``[UI]`` Optimized UI for smaller displays (tablets, smartphones, etc.)

- ``[UI]`` Android and iOS apps (could simply be a wrapper of the normal
  browser interface)

- ``[UI]`` Support for older browsers not supporting ES6

- ``[UI]`` Quality of life changes for improved/more efficient usability

  * More templates (similar to the metadata)
  * More autocomplete functionality/suggestions (similar to tags)
