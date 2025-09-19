"""
Setup script for Lemmon CLI tool.
"""

from setuptools import setup, find_packages

setup(
    name="lemmon",
    version="0.1.0",
    description="A CLI tool for indexing media files on disk",
    author="Ravi Srinivasan",
    packages=find_packages(),
    entry_points={
        'console_scripts': [
            'lemmon=lemmon.cli:main',
        ],
    },
    python_requires=">=3.6",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
