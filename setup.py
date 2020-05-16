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


with open(os.path.join("kadi", "version.py")) as f:
    exec(f.read())


setup(
    name="kadi",
    version=__version__,
    url="https://kadi4mat.iam-cms.kit.edu/",
    license="Apache-2.0",
    author="Karlsruhe Institute of Technology",
    description="Kadi4Mat, the Karlsruhe Data Infrastructure for Materials Science.",
    packages=find_packages(exclude=("tests", "tests.*")),
    include_package_data=True,
    python_requires=">=3.5",
    zip_safe=False,
    install_requires=[
        "celery>=4.4.2",
        "chardet>=3.0.4",
        "Click>=7.1.1,<8.0.0",
        "elasticsearch-dsl>=7.0.0,<8.0.0",
        "Flask>=1.1.2,<2.0.0",
        "Flask-Babel>=1.0.0",
        "Flask-Login>=0.5.0",
        "Flask-Migrate>=2.5.3",
        "Flask-PluginEngine>=0.3.1",
        "Flask-SQLAlchemy>=2.4.1",
        "flask-talisman>=0.7.0",
        "Flask-WTF>=0.14.3",
        "itsdangerous>=1.1.0,<2.0.0",
        "Jinja2>=2.11.2,<3.0.0",
        "ldap3>=2.7",
        "Markdown>=3.2.1",
        "MarkupSafe>=1.1.1,<2.0.0",
        "marshmallow>=3.5.1",
        "Pillow>=7.1.2",
        "pluggy>=0.13.1",
        "psycopg2-binary>=2.8.5",
        "PyJWT>=1.7.1",
        "python-magic>=0.4.15",
        "sentry-sdk[flask]>=0.14.3",
        "Werkzeug[watchdog]>=1.0.1,<2.0.0",
        "WTForms[email]>=2.3.1,<3.0.0",
    ],
    extras_require={
        "dev": [
            "black>=19.10b0",
            "pre-commit>=2.3.0",
            "pylint>=2.4.4,<2.5.0",
            "pytest>=5.4.1",
            "python-dotenv>=0.13.0",
            "tox>=3.15.0",
        ],
        "docs": [
            "Sphinx>=3.0.3",
            "sphinx-rtd-theme>=0.4.3",
            "sphinxcontrib-httpdomain>=1.7.0",
        ],
    },
    entry_points={"console_scripts": ["kadi=kadi.cli.main:kadi"]},
)
