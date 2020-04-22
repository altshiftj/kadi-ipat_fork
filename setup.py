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

from setuptools import find_packages, setup


with open(os.path.join('kadi', 'version.py')) as f:
    exec(f.read())


setup(
    name='kadi',
    author='Karlsruhe Institute of Technology',
    description='Kadi4Mat',
    version=__version__,
    packages=find_packages(exclude=('tests', 'tests.*')),
    include_package_data=True,
    zip_safe=False,
    install_requires=[
        'celery>=4.3.0',
        'elasticsearch-dsl>=7.0.0,<8.0.0',
        'Flask>=1.0.2',
        'Flask-Babel>=1.0.0',
        'Flask-Login>=0.4.1',
        'Flask-Migrate>=2.4.0',
        'Flask-PluginEngine>=0.3.1',
        'Flask-SQLAlchemy>=2.4.0',
        'flask-talisman>=0.7.0',
        'Flask-WTF>=0.14.2',
        'ldap3>=2.6',
        'Markdown>=3.1.1',
        'marshmallow>=3.0.1',
        'Pillow>=5.4.1',
        'pluggy>=0.13.1',
        'psycopg2-binary>=2.7.7',
        'PyJWT>=1.7.1',
        'python-magic>=0.4.15',
        'sentry-sdk[flask]>=0.13.2',
        'Werkzeug[watchdog]>=0.15',
        'WTForms[email]>=2.3.0',
    ],
    extras_require={
        'dev': [
            'pylint>=2.3.1',
            'pytest>=4.3.1',
            'python-dotenv>=0.10.1',
        ],
        'docs': [
            'Sphinx>=2.0.0,<=3.0.1',
            'sphinx-rtd-theme>=0.4.3',
            'sphinxcontrib-httpdomain>=1.7.0',
        ],
    },
    entry_points={
        'console_scripts': [
            'kadi=kadi.cli.main:kadi',
        ],
    },
)
