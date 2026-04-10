from setuptools import find_packages, setup
import os

package_name = 'semantic_dummy'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Add this line to install launch files:
        (os.path.join('share', package_name, 'launch'), ['launch/dummy_analyzer.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='your_name',
    maintainer_email='your_email@todo.todo',
    description='Dummy version of semantic-map-analyzer',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'dummy_analyzer = semantic_dummy.dummy_node:main'
        ],
    },
)