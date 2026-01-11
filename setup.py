from setuptools import setup, find_packages

setup(
    name="ur10",
    version="0.1.0",
    description="UR10 driver for the ARK framework",
    author="Aditya Kamireddypalli",
    author_email="adityakamireddypalli@gmail.com",
    packages=find_packages(),
    install_requires=[
        "ark",
        "numpy",
        "scipy",
     ],
     classifiers=[
         "Programming Language :: Python :: 3",
         "License :: OSI Approved :: MIT License",
         "Operating System :: OS Independent",
     ],
     python_requires='>=3.10',
 )
