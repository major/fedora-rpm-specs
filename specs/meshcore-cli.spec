Name:           meshcore-cli
Version:        1.6.20
Release:        %autorelease
Summary:        Command line interface to MeshCore companion radios and repeaters

License:        MIT
URL:            https://github.com/meshcore-dev/meshcore-cli
Source:         %{pypi_source meshcore_cli}

BuildSystem:    pyproject
BuildOption(install): -l meshcore_cli

BuildArch:      noarch

BuildRequires:  python3dist(pytest)
# Imported directly, but upstream only gets it through meshcore
BuildRequires:  python3dist(pyserial)
Requires:       python3dist(pyserial)
# BLE connections go through BlueZ
Recommends:     bluez

%description
meshcore-cli connects to a MeshCore companion radio over Bluetooth Low
Energy, TCP or serial and lets you control it from a terminal. Commands can
be given as arguments, read from a script, or typed in an interactive mode
with history and completion. It sends and receives messages, manages
contacts and channels, and administers remote repeaters, rooms and sensors.
It can also talk to a repeater directly over serial.


%prep -a
%if 0%{?fedora} && 0%{?fedora} < 45
# Fedora 44 has zeroconf 0.118; the few calls used for mDNS discovery work with it
%pyproject_patch_dependency zeroconf:drop_lower
%endif
# Module, not a script
sed -i '1{/^#!/d}' src/meshcore_cli/meshcore_cli.py
# Examples go to %%doc
chmod -x scripts/* sxmo/*


%check -a
# All tests use mocks; none needs a radio
%pytest -v tests


%files -f %{pyproject_files}
%doc README.md scripts sxmo
%{_bindir}/meshcli
%{_bindir}/meshcore-cli


%changelog
%autochangelog
