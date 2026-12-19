%global srcname pyroute2

%global _description \
PyRoute2 provides several levels of API to work with Netlink\
protocols, such as Generic Netlink, RTNL, TaskStats, NFNetlink,\
IPQ.

Name: python-%{srcname}
Version: 0.9.8
Release: %autorelease
Summary: Pure Python netlink library
License: GPL-2.0-or-later OR Apache-2.0
URL: https://github.com/svinota/%{srcname}

BuildArch: noarch
Source0: %{pypi_source pyroute2}

BuildSystem:    pyproject
BuildOption(install):  -l pyroute2

BuildRequires: python%{python3_pkgversion}-devel
BuildRequires: python%{python3_pkgversion}-setuptools
# tests
BuildRequires: python3-pytest-asyncio

%install -a
# rpmlint: non-executable-script - these ship a #!/usr/bin/env python shebang
sed -i '1s|^#!.*|#!/usr/bin/python3|' \
    %{buildroot}%{python3_sitelib}/%{srcname}/config/test_platform.py \
    %{buildroot}%{python3_sitelib}/%{srcname}/netlink/diag/ss2.py
chmod 0755 %{buildroot}%{python3_sitelib}/%{srcname}/config/test_platform.py
chmod 0755 %{buildroot}%{python3_sitelib}/%{srcname}/netlink/diag/ss2.py


%description %{_description}


%package -n python%{python3_pkgversion}-%{srcname}
Summary: %{summary}
%description -n python%{python3_pkgversion}-%{srcname} %{_description}


%files -n python%{python3_pkgversion}-%{srcname} -f %{pyproject_files}
%{_bindir}/ss2
%{_bindir}/dhcp-server-detector
%{_bindir}/pyroute2-decoder
%{_bindir}/%{srcname}-dhcp-client
%{_bindir}/%{srcname}-test-platform
%doc README* CHANGELOG.rst
%license LICENSE.GPL-2.0-or-later LICENSE.Apache-2.0

%changelog
%autochangelog
