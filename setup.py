from setuptools import find_packages, setup

with open('kadi/version.py') as f:
    exec(f.read())

setup(
    name='kadi',
    version=__version__,
    description='Kadi4Mat',
    packages=find_packages(),
    include_package_data=True,
    zip_safe=False,
    install_requires=[
        'celery>=4.3.0',
        'closure>=20190417',
        'cssmin>=0.2.0',
        'elasticsearch>=7.0.0,<8.0.0',
        'Flask>=1.0.2',
        'Flask-Assets>=0.12',
        'Flask-Login>=0.4.1',
        'Flask-Migrate>=2.4.0',
        'Flask-Moment>=0.7.0',
        'Flask-SQLAlchemy>=2.3.2',
        'Flask-WTF>=0.14.2',
        'marshmallow>=2.19.2',
        'Pillow>=5.4.1',
        'psycopg2-binary>=2.7.7',
        'PyJWT>=1.7.1',
        'python-magic>=0.4.15',
    ],
    extras_require={
        'dev': [
            'pytest>=4.3.1',
            'python-dotenv>=0.10.1',
            'Sphinx>=2.0.0',
            'sphinx-rtd-theme>=0.4.3',
        ],
        'docs': [
            'Sphinx>=2.0.0',
            'sphinx-rtd-theme>=0.4.3',
        ],
    },
    entry_points = {
        'console_scripts': [
            'kadi=kadi.cli.main:kadi',
        ],
    },
)
