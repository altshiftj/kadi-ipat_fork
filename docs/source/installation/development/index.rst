.. _installation-development:

Development
===========

This section describes how to install Kadi4Mat in a development environment.
There are currently three ways to perform the installation: :ref:`manual
<installation-development-manual>` installation, installation via :ref:`Docker
<installation-development-docker>` containers and a :ref:`hybrid
<installation-development-hybrid>` installation combining both approaches.
Manual installation, as well as the hybrid approach, include quite a few more
manual configurations. However, these approaches also offer much more
flexibility in terms of how the development environment is set up and are
therefore the recommended way of installation at the moment.

Regardless of the method of installation, the first step is always to obtain
the source code of Kadi4Mat using `git <https://git-scm.com>`__. For this, it
is recommended to create a fork of the `main repository
<https://gitlab.com/iam-cms/kadi>`__ first. Afterwards, the code can be cloned
into a local directory via SSH (recommended, see also the official `GitLab
documentation <https://docs.gitlab.com/ee/ssh/README.html>`__) or HTTPS. Note
that the ``<username>`` placeholder in the following command needs to be
substituted with the correct username/namespace that the new fork resides in:

.. code-block:: bash

    git clone git@gitlab.com:<username>/kadi.git ${HOME}/workspace/kadi

This will copy the code into the ``workspace/kadi`` directory in the current
user's home directory. This directory can of course be changed freely, however,
the rest of this documentation assumes that the source code resides there.

To be able to update the code from the central repository, it should be added
as an additional remote, often called ``upstream`` (note that the default
remote after cloning, pointing to the new fork, is always called ``origin``):

.. code-block:: bash

    cd ${HOME}/workspace/kadi
    git remote add upstream git@gitlab.com:iam-cms/kadi.git

.. toctree::
    :maxdepth: 1

    manual
    docker
    hybrid
