from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="psychology-ai-assistant",
    version="0.1.0",
    author="Il Tuo Nome",
    author_email="tua.email@example.com",
    description="Un assistente psicologico AI con web scraping e gestione emozioni",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Education",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
    python_requires=">=3.8",
    install_requires=[
        "streamlit>=1.28.0",
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.2",
        "pillow>=10.0.1",
    ],
    entry_points={
        "console_scripts": [
            "psychology-ai=run:main",
        ],
    },
)