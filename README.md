# JUN Image Inspector

![Version](https://img.shields.io/badge/version-1.1.0-blue)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A local-first image privacy and digital forensics tool
for metadata inspection, content provenance verification,
and binary integrity analysis.

## What can you do with it?

| Goal | Capability |
| --- | --- |
| Check privacy before sharing a JPEG | Inspect EXIF, XMP, IPTC and GPS metadata |
| Remove selected metadata | Local cleaning with original-file preservation and format-specific safeguards |
| Inspect content provenance | C2PA signature and certificate trust checks |
| Explore HDR images | Read-only MPF and HDR gain-map metadata analysis |
| Compare files | SHA-256, binary, pixel and ICC profile integrity checks |

The tool currently supports JPEG. Metadata and C2PA findings are evidence about available metadata or provenance; missing metadata does not prove an image is AI-generated or authentic.

[Installation](#installation) · [Usage](#usage) · [API endpoints](#api-endpoints) · [Limitations](#limitations)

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
- JPEG MPF (Multi-Picture Format) structure inspection
- Embedded image offset, size and structure reporting
- Apple HDR Gain Map metadata detection
- Adobe HDR gain parameters and Apple headroom analysis
- HDR analysis visualization in the web interface

## Architecture

```mermaid
flowchart TD
    A[Web Interface] --> B[FastAPI]
    B --> C[Metadata Engine]
    B --> D[Privacy Engine]
    B --> E[C2PA Engine]
    B --> F[Structure Engine]
    B --> G[Binary Verification]
    B --> K[MPF Parser]
    B --> L[HDR Metadata Analyzer]
    K --> L
    C --> H[ExifTool]
    E --> I[c2patool]
    F --> J[Integrity Policy]
    G --> J
```

## Installation

### Requirements

- Python 3.11.7 (tested for v1.1.0)
- ExifTool
- c2patool

### macOS

```bash
git clone https://github.com/junya17/jun-image-inspector.git
cd jun-image-inspector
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
| POST | /hdr/inspect | Read-only MPF and HDR metadata inspection |

## Security Design

- Fail-closed C2PA protection
- Fail-closed MPF modification protection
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
| Automated regression tests (v1.1.0) | 17/17 passed |
| HDR API input checks | 4/4 passed |
| HDR sample original-file SHA-256 comparison | Passed |
| MPF modification protection (real image) | Passed |
| Normal JPEG cleaning regression checks | 6/6 passed |

These results are not a guarantee of security.

## Limitations

- JPEG support only
- HDR Gain Map detection currently requires supported Apple auxiliary-image metadata
- Gain Map pixels are not independently validated
- HDR image reconstruction is not implemented
- Metadata cleaning is blocked for detected MPF images
- MPF image entries and boundaries are inspected, but complete format validation is not guaranteed
- Auxiliary image extraction is experimental and not exposed through the HDR API
- Unsupported HDR formats may not be identified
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

## Feedback and related projects

Bug reports, reproducible experiments and technical feedback are welcome via [GitHub Issues](https://github.com/junya17/jun-image-inspector/issues). Please avoid including private images, credentials, network identifiers or other sensitive data in public reports.

Explore more technical projects on [Junya Taniguchi's GitHub profile](https://github.com/junya17).
