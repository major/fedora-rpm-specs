Name:           python-pyserial-asyncio-fast
Version:        0.16
Release:        %autorelease
Summary:        Fast asyncio extension for pySerial

License:        BSD-3-Clause
URL:            https://github.com/home-assistant-libs/pyserial-asyncio-fast
Source:         %{pypi_source pyserial_asyncio_fast}
# Tests: use new_event_loop(); get_event_loop() no longer creates one on Python 3.14+
Patch:          %{url}/commit/a658ed8c16.patch

BuildSystem:    pyproject
BuildOption(install): -l serial_asyncio_fast

BuildArch:      noarch

BuildRequires:  python3dist(pytest)

%global _description %{expand:
Async I/O extension package for the Python Serial Port Extension for
OSX, Linux, BSD. It depends on pySerial and is compatible with Python
3.9 and later.

This is a fork of pyserial-asyncio, maintained by the Home Assistant
libraries team. It implements eager writes like the asyncio selector
transports in CPython, which reduces overhead because the writer is no
longer added to and removed from the event loop all the time. Its module
is serial_asyncio_fast, so it can be installed next to pyserial-asyncio.}

%description %_description

%package -n     python3-pyserial-asyncio-fast
Summary:        %{summary}

%description -n python3-pyserial-asyncio-fast %_description


%prep -a
# Library module, not a script
sed -i '1{/^#!/d}' serial_asyncio_fast/__init__.py


%check -a
# test_asyncio talks to itself over a socket on 127.0.0.1
%pytest -v test


%files -n python3-pyserial-asyncio-fast -f %{pyproject_files}
%doc README.rst


%changelog
%autochangelog
