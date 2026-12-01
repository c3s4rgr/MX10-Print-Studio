# Building MX10 Print Studio v1.0.1

## Environment
Windows 11 x64, Python 3.15 x64 (use the original patch version if available), Inno Setup 6. The dependency snapshot records the original Python packages, not wheel hashes or native toolchain versions. This is a version-pinned rebuild procedure, not a guarantee of identical binary output.

## Build
Clone the repository, including LICENSE, THIRD_PARTY_NOTICES.md and third_party_licenses/. Run `Compilar_release.bat` from CMD. The script creates `.venv-release`, installs the recorded versions, checks dependencies, builds using `MX10_Print_Studio.spec` and compiles `MX10.iss`. Output is in dist/ and Output/. If Inno Setup is elsewhere, open MX10.iss manually after building the executable. Save build-environment.txt with build records (do not publish private paths). The original Compilar_v10.bat is a legacy, unpinned build path.

## Replacing libraries
After the first build, install a compatible locally modified wheel into `.venv-release` using `.venv-release\Scripts\python.exe -m pip install --no-deps --force-reinstall PATH_TO_WHEEL`. For pystray, build the wheel from the modified source first using its upstream build instructions. Run `Compilar_release.bat --reuse` to package without reinstalling dependencies. For PyMuPDF/MuPDF, follow the matching upstream native build instructions and install the resulting compatible wheel before running --reuse. Check the resulting executable on Windows. No signature or technical restriction is intentionally required to run a modified build.

The release draft includes source archives for PyMuPDF 1.28.2, MuPDF 1.28.2 and pystray 0.19.5. Verify exact archive contents and correspondence with the binary before public distribution. See THIRD_PARTY_NOTICES.md. This procedure has not yet been exercised on Windows and does not certify license compliance.
