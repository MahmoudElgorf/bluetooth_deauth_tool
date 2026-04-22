#!/usr/bin/env python3
"""
Setup script for Bluetooth Deauthentication Tool
"""

from setuptools import setup, find_packages

setup(
    name="bluetooth-deauth-tool",
    version="1.0.0",
    author="[Your Name]",
    author_email="[Your Email]",
    description="Bluetooth Security Research Tool for Educational Purposes",
    long_description=open("README.md", "r", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/[your-username]/bluetooth-deauth-tool",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "Topic :: Security",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Operating System :: POSIX :: Linux",
    ],
    python_requires=">=3.8",
    install_requires=[
        "PyQt5>=5.15.0",
        "bleak>=0.21.0",
        "pandas>=2.0.0",
        "colorlog>=6.7.0",
        "reportlab>=4.0.0",
        "matplotlib>=3.7.0",
        "psutil>=5.9.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "flake8>=6.0.0",
            "black>=23.0.0",
        ],
        "gui": [
            "Pillow>=10.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "bluesnip=main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "gui": ["resources/*.png", "resources/*.ico", "*.qss"],
    },
)