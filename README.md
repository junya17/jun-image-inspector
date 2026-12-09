# JUN Image Inspector

![Version](https://img.shields.io/badge/version-0.6.2-blue)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A local-first image privacy and digital forensics tool
for metadata inspection, content provenance verification,
and binary integrity analysis.

## Features

- EXIF, XMP and IPTC metadata inspection
- GPS and personal information detection
- Selective metadata removal
- Metadata-based AI editing detection
- C2PA signature and certificate trust verification
- JPEG marker and JUMBF structure inspection
- SHA-256 file hashing
- Strict binary comparison
- Pixel and ICC profile integrity verification
- Local web interface and REST API

## Architecture

```mermaid
flowchart TD
    A[Web Interface] --> B[FastAPI]
    B --> C[Metadata Engine]
    B --> D[Privacy Engine]
    B --> E[C2PA Engine]
    B --> F[Structure Engine]
    B --> G[Binary Verification]
    C --> H[ExifTool]
    E --> I[c2patool]
    F --> J[Integrity Policy]
    G --> J
```

## Installation

### Requirements

- Python 3.14 (tested version)
- ExifTool
- c2patool

### macOS

```bash
brew install exiftool c2patool
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Usage

```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

Web interface:
http://127.0.0.1:8000

API documentation:
http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /analyze | Image metadata analysis |
| POST | /clean | GPS metadata removal |
| POST | /clean/selective | Selective metadata removal |
| POST | /c2pa/inspect | Provenance inspection |
| POST | /c2pa/validate | Structure validation |
| POST | /c2pa/compare | Binary comparison |

## Security Design

- Fail-closed C2PA protection
- 60-megapixel limit for pixel hashing


- Local-first processing
- Original file preservation
- Restricted external tool resolution
- External process timeouts
- File size and signature checks
- C2PA provenance protection in metadata cleaning
- Separate signature validity and certificate trust

## Security Testing

Initial development checks:

| Test | Result |
|------|--------|
| JPEG unit tests | 5/5 passed |
| Gitleaks | No secrets detected |
| pip-audit | No known vulnerabilities detected |
| Bandit High | 0 findings |
| Bandit Medium | 0 findings |
| Bandit Low | 8 findings |
| Basic API input tests | 3/3 passed |

These results are not a guarantee of security.

## Limitations

- JPEG support only
- Limited JUMBF structure coverage
- Full semantic validation is not implemented
- Missing C2PA data does not prove absence of AI use
- AI analysis relies on available metadata
- Experimental provenance removal is not exposed via API
- External tool integrity is not cryptographically verified
- Not independently security audited
- Not intended for public-facing server deployment

## Roadmap

- Expanded automated test coverage
- Batch image analysis
- Additional image formats
- Forensic report generation
- Desktop application

## License

MIT License. See LICENSE for details.
External tools retain their respective licenses.

## Author

Junya Taniguchi

GitHub: https://github.com/junya17
