%global desc %{expand: \
Glances is a cross-platform monitoring tool which aims to present a large
amount of monitoring information through a curses or Web based interface.
The information dynamically adapts depending on the size of the user interface

It can also work in client/server mode. Remote monitoring could be done via
terminal, Web interface or API (XML-RPC and RESTful). Stats can also be
exported to files or external time/value databases.

Glances is written in Python and uses libraries to grab information from your
system. It is based on an open architecture where developers can add new 
plugins or exports modules.}

Name:		glances	
Version:	4.5.10
Release:	%autorelease
Summary:	A cross-platform system monitoring tool

License:	LGPL-3.0-only AND MIT
URL:		https://nicolargo.github.io/glances/
Source0:	https://github.com/nicolargo/glances/archive/v%{version}/%{name}-%{version}.tar.gz
Source1:	%{name}.service

Patch0:		disable-update-check.patch

BuildArch:	noarch

BuildRequires:	python3-devel
BuildRequires:	systemd-units
# python3-selenium is not available in EPEL yet
%if 0%{?fedora}
BuildRequires:	python3-selenium
%endif
Requires:	python3-fastapi
# See: “Consider not depending on orjson due to security vulnerabilities,”
# https://github.com/nicolargo/glances/issues/3934. Glances will use ujson as a
# fallback from orjson, and if neither is available, then it will use the
# standard library’s json module.
Requires:	python3-uvicorn

%description
%{desc}

%prep
%autosetup -p1 -n %{name}-%{version}

# pyinstrument
sed -i '/pyinstrument/d' pyproject.toml

%if 0%{?rhel}
# # EPEL setuptools 69.x lacks PEP 639 SPDX; use the legacy table form.
sed -i 's/^license = "LGPL-3.0-only"$/license = {text = "LGPL-3.0-only"}/' pyproject.toml
%endif

%generate_buildrequires
%pyproject_buildrequires -t

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files glances

mkdir -p %{buildroot}%{_unitdir}
install -p -m 644 %{SOURCE1} %{buildroot}%{_unitdir}/%{name}.service
install -D -p -m 644 conf/glances.conf $RPM_BUILD_ROOT/etc/glances/glances.conf

%check
%tox

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files -n glances -f %{pyproject_files}
%doc AUTHORS COPYING README.rst
%dir %{_sysconfdir}/glances
%config(noreplace) %{_sysconfdir}/glances/glances.conf
%exclude %{_datadir}/doc/glances
%{_bindir}/glances
%{_datadir}/man/man1/glances.1*
%{_unitdir}/%{name}.service

%changelog
%autochangelog
