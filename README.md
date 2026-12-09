# JUN Image Inspector

Version 0.6.1

Local Image Privacy & Digital Forensics Tool

## Overview

A local-first image inspection tool for metadata analysis,
privacy protection, C2PA verification and binary comparison.

## Features

- EXIF / XMP / IPTC metadata analysis
- GPS and privacy information detection
- Selective metadata removal
- Metadata-based AI editing detection
- C2PA signature verification
- Certificate trust assessment
- JPEG marker validation
- Recursive JUMBF box inspection
- SHA-256 file hashing
- Pixel and ICC profile comparison
- Strict binary verification
- FastAPI REST API
- Local Web UI

## Architecture

Browser -> FastAPI -> Inspection Engines

## Requirements

- Python
- ExifTool
- c2patool
- Pillow
- FastAPI
- Uvicorn
- python-multipart

## Start

    source .venv/bin/activate
    uvicorn main:app --host 127.0.0.1 --port 8000

Open http://127.0.0.1:8000

## API

- POST /analyze
- POST /clean
- POST /clean/selective
- POST /c2pa/inspect
- POST /c2pa/validate
- POST /c2pa/compare

## Tests

    python -m unittest discover -s tests -v

## Security Policy

- Preserve original files.
- Protect embedded C2PA provenance.
- Reject unsupported structures.
- Separate signature validity from certificate trust.
- Never interpret missing provenance as proof of no AI use.

## Limitations

- JPEG support only.
- Limited JUMBF structure support.
- Full semantic validation is not implemented.
- C2PA removal API is not enabled.
- Automated test coverage is limited.
- Not independently security audited.


## License

This project is licensed under the MIT License.
See the LICENSE file for details.

## Author

Junya Taniguchi

GitHub: https://github.com/junya17
