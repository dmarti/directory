# Directory

This is a directory of companies in the surveillance advertising industry.

Sources include

 * California data broker registry

 * Interactive Advertising Bureau member list

 * Transparency and Consent Framework vendor list

#TODO suggest additional sources


## Repository layout

 * archive: downloaded files kept permanently.

 * public: Web site

 * tmp: Temporary files built from content in archive

 * tools: Scripts for processing of archive files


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
