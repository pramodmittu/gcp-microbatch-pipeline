import setuptools
setuptools.setup(
    name='parquet-to-bq',
    version='1.0',
    install_requires=[
        'apache-beam[gcp]',
        'pyarrow',
    ]
)
EOF
