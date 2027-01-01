%global upname pytest-remotedata
%global srcname pytest_remotedata
%global sum Pytest plugin for controlling remote data access

Name:           python-%{upname}
Version:        0.4.3
Release:        %autorelease
Summary:        %{sum}

License:        BSD-3-Clause
URL:            https://github.com/astropy/pytest-remotedata
Source0:        %{pypi_source %{srcname}}

BuildArch:      noarch
BuildRequires:  python3-devel

%global _description %{expand:
This package provides a plugin for the pytest framework that allows developers
to control unit tests that require access to data from the internet. 

Many software packages provide features that require access to data from the
internet. These features need to be tested, but unit tests that access the
internet can dominate the overall runtime of a test suite. The pytest-remotedata
plugin allows developers to indicate which unit tests require access to the
internet, and to control when and whether such tests should execute as part of
any given run of the test suite.}

%description %_description

%package -n python3-%{upname}
Summary:        %{sum}

%description -n python3-%{upname} %_description

%prep
%autosetup -n %{srcname}-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files pytest_remotedata

%check
# Deselect tests that require internet
%pytest \
--deselect "test_strict_with_decorator.py::test_internet_access" \
--deselect "tests/test_strict_check.py::test_default_behavior" \
--deselect "tests/test_strict_check.py::test_strict_with_decorator[any]"


%files -n python3-%{upname} -f %{pyproject_files}
%license LICENSE.rst
%doc CHANGES.rst README.rst

%changelog
%autochangelog
