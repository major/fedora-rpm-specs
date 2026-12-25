%bcond_without tests

Name:      pyee
Version:   16.1.2
Release:   %autorelease
Summary:   A port of node.js's EventEmitter to python
License:   MIT
URL:       https://github.com/jfhbrook/pyee
Source0:   https://github.com/jfhbrook/%{name}/archive/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildArch: noarch

BuildRequires: python3-devel
%if %{with tests}
BuildRequires: python3-pytest
BuildRequires: python3-pytest-asyncio
BuildRequires: python3-pytest-trio
BuildRequires: python3-trio
BuildRequires: python3-twisted
%endif

%description
A port of node.js's EventEmitter to python.

%package -n python3-ee
Summary:       A port of node.js's EventEmitter to python

%description -n python3-ee
A port of node.js's EventEmitter to python.

%prep
%autosetup -p1
# pytest 9+ native [tool.pytest] requires addopts to be a list
sed -i 's/^addopts = "--verbose -s"$/addopts = ["--verbose", "-s"]/' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files %{name}

%check
# pyee.trio/pyee.twisted are optional backends with optional deps
%pyproject_check_import -e pyee.trio -e pyee.twisted
%if %{with tests}
%pytest -v
%endif

%files -n python3-ee -f %{pyproject_files}
%license LICENSE

%changelog
%autochangelog
