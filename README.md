## Repository layout

 * archive: downloaded files kept permanently.

 * public: Web site

 * tmp: Temporary files built from content in archive

 * tools: Scrips for processing


## Developer info

### Dependencies

The project uses Python 3 with the following dependencies:

- `pytest` - Testing framework
- `black` - Code formatter

### Running tests

Run all tests:
```bash
cd tools && python3 -m pytest -v
```

Run a specific test:
```bash
cd tools && python3 -m pytest -v test_common.py::TestToEscapedName::test_simple_filename
```

Run a specific test class:
```bash
cd tools && python3 -m pytest -v test_common.py::TestToEscapedName
```