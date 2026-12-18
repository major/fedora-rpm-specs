Name:           python-bleak
Version:        3.1.0
Release:        %autorelease
Summary:        Bluetooth Low Energy platform Agnostic Klient

License:        MIT
URL:            https://github.com/hbldh/bleak
# The PyPI sdist does not ship the tests
Source:         %{url}/archive/v%{version}/bleak-%{version}.tar.gz

BuildArch:      noarch
BuildSystem:    pyproject
BuildOption(install): -l bleak
# Only the BlueZ backend can be imported on Linux
BuildOption(check): -e 'bleak.backends.android*' -e 'bleak.backends.p4android*' -e 'bleak.backends.corebluetooth*' -e 'bleak.backends.winrt*'

# Tests
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(pytest-asyncio)
# The *_real_dbus tests start a private dbus-daemon with a fake BlueZ
BuildRequires:  dbus-daemon

%global _description %{expand:
Bleak is a GATT client software, capable of connecting to Bluetooth Low
Energy (BLE) devices acting as GATT servers. It provides an asynchronous,
cross-platform Python API to scan for, connect to and interact with BLE
devices. On Linux it talks to BlueZ over D-Bus.}

%description %_description

%package -n     python3-bleak
Summary:        %{summary}
# BlueZ is the only supported backend on Linux
Recommends:     bluez

%description -n python3-bleak %_description


%prep -a
# Fedora's uv-build is newer than the upper bound upstream pins
%pyproject_patch_dependency uv-build:drop_upper
# No coverage in the package build; the warning filter would import coverage
sed -i -e '/^--cov/d' -e '/coverage.exceptions.CoverageWarning/d' pyproject.toml
# Examples go to %%doc; drop VCS leftovers
find examples -name .gitignore -delete


%check -a
# tests/integration needs bumble (not packaged) and a virtual HCI controller;
# the winrt and corebluetooth backend tests are for other platforms.
%pytest -v \
    --ignore=tests/integration \
    --ignore=tests/backends/winrt \
    --ignore=tests/backends/corebluetooth


%files -n python3-bleak -f %{pyproject_files}
%doc README.rst CHANGELOG.rst AUTHORS.rst examples


%changelog
%autochangelog
