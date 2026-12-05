# gphoto-manager

Script to manage [Google Photos][1]

## Command line

The package installs a `gphoto-manager` command; it can also be run as
`python -m gphoto_manager`:

```sh
gphoto-manager --help
gphoto-manager --version
gphoto-manager takeout --help
```

## Development

Install the project with its development dependencies and run the tests:

```sh
pip install -e ".[dev]"
pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for environment setup details.

[1]: https://photos.google.com/
