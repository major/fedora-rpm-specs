Name:           python-meshcore
Version:        2.3.24
Release:        %autorelease
Summary:        Python library for communicating with MeshCore companion radios

License:        MIT
URL:            https://github.com/fdlamotte/meshcore_py
Source:         %{pypi_source meshcore}

BuildSystem:    pyproject
BuildOption(install): -l meshcore

BuildArch:      noarch

# Needed here, not only from the buildsystem: %%py3_shebang_fix in %%prep comes from
# python3-devel, and %%prep runs before the generated BuildRequires are installed
BuildRequires:  python3-devel
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(pytest-asyncio)

%global _description %{expand:
MeshCore is a lightweight LoRa mesh networking firmware. This library
talks to a MeshCore companion radio over serial, TCP or Bluetooth Low
Energy, with an asyncio, event-based API: send and receive messages,
manage contacts and channels, read telemetry and change device settings.}

%description %_description

%package -n     python3-meshcore
Summary:        %{summary}

%description -n python3-meshcore %_description


%prep -a
# Fedora ships PyCryptodome only as pycryptodomex (the Cryptodome namespace)
sed -i 's/"pycryptodome"/"pycryptodomex"/' pyproject.toml
sed -i -E 's/\b(from|import) Crypto([. ])/\1 Cryptodome\2/' $(grep -rlE '(from|import) Crypto[. ]' src tests)
# Examples go to %%doc: Unix line endings, no env shebangs
sed -i 's/\r$//' examples/*.py
%py3_shebang_fix examples



%check -a
# All tests use mocks; none needs a radio
%pytest -v tests


%files -n python3-meshcore -f %{pyproject_files}
%doc README.md examples


%changelog
%autochangelog
