# Building MX10 Print Studio

## Build environment

- Windows 11 (64-bit)
- Python 3.15 (64-bit)
- PyInstaller 6.22.3
- Inno Setup 6

## Build instructions

1. Download or clone this repository.
2. Create a Python virtual environment.
3. Install the dependencies listed in `requirements-build-snapshot.txt`.
4. Run `Compilar_v10.bat`.
5. Open `MX10.iss` in Inno Setup.
6. Compile the installer.

The generated executable and installer will be located in the `dist` and `Output` directories.

## Third-party source code

The following source archives are provided with Release v1.0.1:

- `pymupdf-1.28.2.tar.gz`
- `mupdf-1.28.2-source.tar.gz`
- `pystray-0.19.5.tar.gz`

## Modified libraries

Users may modify the source code and rebuild the application using compatible modified versions of its dependencies.

To use a modified library, install it into the build environment before packaging the application. Ensure that the build script does not overwrite the modified dependency.

## Licensing

MX10 Print Studio is distributed under the GNU AGPL v3.0 license.

Third-party components retain their respective licenses. See `THIRD_PARTY_NOTICES.md` and `third_party_licenses/` for additional information.
