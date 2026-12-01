# Third-party notices — MX10 Print Studio v1.0.1

Project: https://github.com/c3s4rgr/MX10-Print-Studio
Project license selected by maintainer: GNU AGPL v3.

## Scope

This is a preliminary inventory, not a certification of redistribution compliance.
The `third_party_licenses/` directory preserves license and copyright documents
collected from the original build virtual environment. It includes build-only
tools as well as runtime packages; inclusion does not imply that every package
is shipped. `requirements-build-snapshot.txt` records the environment, not a
verified reproducible build lock. Third-party works remain under their own terms.

## Principal dependencies

| Component | Version | Terms identified |
| --- | --- | --- |
| Bleak | 2.1.1 | MIT |
| Pillow | 12.3.0 | PIL/Pillow and bundled notices |
| PyMuPDF | 1.28.2 | AGPL v3 or Artifex commercial license |
| pystray | 0.19.5 | LGPL v3 |
| PyInstaller | 6.22.3 | GPL with distribution exception and other terms |
| PyWinRT runtime | 4.2.1 | MIT |
| PyWinRT Windows bindings | 4!10.0.28000.2957 | MIT |
| Other Python packages | See snapshot | See preserved notices |

PyMuPDF's collected COPYING contains only a short dual-license statement;
it does not contain the full AGPL text. The project LICENSE must be retained.
See https://www.gnu.org/licenses/agpl-3.0.html and https://pymupdf.io/licensing.
The matching corresponding source for PyMuPDF and MuPDF and other covered
components must be provided as required, not just the source of this application.
For pystray, verify the LGPL requirements for a frozen executable, including
the user's ability to modify/replace the library and relink as applicable.

## References and outstanding provenance

- Protocol documentation: https://github.com/ouor/my-bt-printers/blob/main/docs/devices/MX10.md
- PyInstaller: https://pyinstaller.org/en/stable/license.html
- PyMuPDF: https://github.com/pymupdf/PyMuPDF
- MuPDF: https://mupdf.com/
- Inno Setup: https://jrsoftware.org/

Before public binary release, verify the exact upstream source revisions and
license obligations for any copied/adapted code, native libraries (including
Python, Tcl/Tk, OpenSSL, libffi, libtommath, zlib, MuPDF and Microsoft runtime),
Pillow/MuPDF embedded components, and the installed Inno Setup version.
Check the actual executable contents and provide all required notices and
corresponding source. Include the applicable notices with the installer itself.
The following DLL names were observed in the PyInstaller Analysis-00.toc;
this is not an exhaustive inventory of embedded components:

- `MSVCP140.dll`
- `VCRUNTIME140.dll`
- `VCRUNTIME140_1.dll`
- `libcrypto-3.dll`
- `libffi-8.dll`
- `libssl-3.dll`
- `libtommath.dll`
- `mupdfcpp64.dll`
- `python3.dll`
- `python315.dll`
- `tcl90.dll`
- `tcl9tk90.dll`
- `zlib1.dll`
