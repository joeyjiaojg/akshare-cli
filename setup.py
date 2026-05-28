from setuptools import setup, find_packages

setup(
    name='akshare-cli',
    version='0.1.0',
    packages=find_packages(),
    install_requires=[
        'akshare>=1.0.0',
        'pandas>=1.0.0',
        'click>=8.0.0',
    ],
    entry_points={
        'console_scripts': [
            'akshare-cli=akshare_cli:main',
        ],
    },
    author='Joey Jiao',
    author_email='joeyjiaojg@qq.com',
    description='Command line interface for akshare library',
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    url='https://github.com/joeyjiaojg/akshare-cli',
    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.8',
)
