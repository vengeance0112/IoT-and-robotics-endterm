from os.path import isfile
from glob import glob
from setuptools import setup

name = 'mobile_manipulator_demo'

setup(
    name=name,
    version='1.0.0',
    packages=[name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + name]),
        ('share/' + name, ['package.xml']),
        *[(f'share/{name}/{folder}', [file for file in glob(f'{folder}/*') if isfile(file)])
          for folder in ('description', 'config', 'worlds', 'launch')],
    ],
    entry_points={'console_scripts': ['mission = mobile_manipulator_demo.mission:main']},
)
