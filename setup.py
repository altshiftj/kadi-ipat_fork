# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
import os

from setuptools import find_packages
from setuptools import setup


with open(os.path.join("kadi", "version.py"), encoding="utf-8") as f:
    exec(f.read())


with open("README.md", encoding="utf-8") as f:
    long_description = f.read()


setup(
    name="kadi",
    version=__version__,
    license="Apache-2.0",
    author="Karlsruhe Institute of Technology",
    description="Kadi4Mat, the Karlsruhe Data Infrastructure for Materials Science.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://kadi.iam-cms.kit.edu",
    project_urls={
        "Code": "https://gitlab.com/iam-cms/kadi",
        "Documentation": "https://kadi4mat.readthedocs.io/en/latest",
    },
    packages=find_packages(exclude=("tests", "tests.*")),
    include_package_data=True,
    python_requires=">=3.6",
    zip_safe=False,
    classifiers=[
        "Development Status :: 4 - Beta",
        "License :: OSI Approved :: Apache Software License",
        "Operating System :: POSIX :: Linux",
        "Programming Language :: JavaScript",
        "Programming Language :: Python :: 3",
    ],
    install_requires=[
        "alembic>=1.6.5,<1.7.0",
        "Authlib>=0.15.3,<0.16.0",
        "celery>=4.4.7,<5.0.0",
        "chardet>=4.0.0,<5.0.0",
        "click>=7.1.2,<8.0.0",
        "defusedxml>=0.7.1,<0.8.0",
        "elasticsearch-dsl>=7.3.0,<8.0.0",
        "Flask>=1.1.4,<2.0.0",
        "Flask-Babel>=2.0.0,<3.0.0",
        "Flask-Limiter>=1.4.0,<2.0.0",
        "Flask-Login>=0.5.0,<0.6.0",
        "Flask-Migrate>=3.0.1,<4.0.0",
        "Flask-SQLAlchemy>=2.5.1,<3.0.0",
        "flask-talisman>=0.7.0,<0.8.0",
        "Flask-WTF>=0.15.1,<0.16.0",
        "fpdf2>=2.3.5,<3.0.0",
        "itsdangerous>=1.1.0,<2.0.0",
        "Jinja2>=2.11.3,<3.0.0",
        "ldap3>=2.9.0,<3.0.0",
        "Markdown>=3.3.4,<4.0.0",
        "MarkupSafe>=1.1.1,<2.0.0",
        "marshmallow>=3.12.1,<4.0.0",
        "Pillow>=8.2.0,<9.0.0",
        "pluggy>=0.13.1,<0.14.0",
        "psycopg2-binary>=2.8.6,<3.0.0",
        "PyJWT>=2.1.0,<3.0.0",
        "python-magic>=0.4.23,<0.5.0",
        "qrcode>=6.1.0,<7.0.0",
        "redis>=3.5.3,<4.0.0",
        "requests>=2.25.1,<3.0.0",
        "sentry-sdk[celery,flask]>=1.1.0,<2.0.0",
        "SQLAlchemy>=1.4.17,<1.5.0",
        "SQLAlchemy-Utils[encrypted]>=0.37.6,<0.38.0",
        "Werkzeug[watchdog]>=1.0.1,<2.0.0",
        "WTForms[email]>=2.3.3,<2.4.0",
    ],
    extras_require={
        "dev": [
            "black==21.5b2",
            "pre-commit>=2.13.0,<3.0.0",
            "pylint>=2.8.3,<2.9.0",
            "pytest>=6.2.4,<7.0.0",
            "pytest-cov>=2.12.1,<3.0.0",
            "python-dotenv>=0.17.1,<0.18.0",
            "tox>=3.23.1,<4.0.0",
        ],
        "docs": [
            "recommonmark>=0.7.1,<0.8.0",
            "Sphinx>=3.5.4,<3.6.0",
            "sphinx-rtd-theme>=0.5.2,<0.6.0",
            "sphinxcontrib-httpdomain>=1.7.0,<1.8.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "kadi=kadi.cli.main:kadi",
        ],
        "kadi_plugins": [
            "zenodo=kadi.plugins.zenodo.plugin",
        ],
    },
)
