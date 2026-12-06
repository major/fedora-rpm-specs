%global modname dateutil

Name:           python-%{modname}
Version:        4.0.0
Release:        %autorelease
Epoch:          1
Summary:        Powerful extensions to the standard datetime module

# According to the LICENSE file:
# - Apache-2.0 applies to all contributions after 2017-12-01, as well as
#   all contributions that have been re-licensed.
# - BSD-3-Clause applies to all code, even that also covered by Apache-2.0
License:        (Apache-2.0 AND BSD-3-Clause) OR BSD-3-Clause

URL:            https://github.com/dateutil/dateutil
Source:         %{pypi_source python_dateutil}

# Remove ctypes mock from sphinx config file
# seems to be incompatible with Python 3.15
# https://github.com/dateutil/dateutil/issues/1472
Patch:          remove-ctypes-mock.patch

# tests/test_tzfile.py::test_gettz_local_abbreviation_without_time_zone_data
# fails when build server is on UTC
Patch:          fix-tests-utc.patch

# when bootstrapping dateutil-freezegun, we cannot run tests
# on RHEL, we do not have or want all test dependencies
%bcond tests %{undefined rhel}

# there's no need to ship the docs in EL
# additionally, they pull in sphinx-rtd-theme which is unwanted
%bcond doc %{undefined rhel}

BuildArch:      noarch
BuildRequires:  python3-devel

# For docs
%if %{with doc}
BuildRequires:  make
BuildRequires:  python3dist(sphinx)
BuildRequires:  python3dist(sphinx-rtd-theme)
%endif

# For tests
%if %{with tests}
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(attrs)
BuildRequires:  python3dist(freezegun)
BuildRequires:  python3dist(hypothesis)
%endif

%global _description \
The dateutil module provides powerful extensions to the standard datetime\
module available in Python.

%description %_description


%package -n python3-%{modname}
Summary:        %summary
Requires:       tzdata

%description -n python3-%{modname}  %_description


%if %{with doc}
%package doc
Summary: API documentation for python-dateutil
%description doc
This package contains %{summary}.
%endif


%prep
%autosetup -p1 -n python_dateutil-%{version}

iconv --from=ISO-8859-1 --to=UTF-8 NEWS > NEWS.new
mv NEWS.new NEWS

# We can rely on system timezone data being installed.
# This dependency would only be needed for the deprecated dateutil.zoneinfo
%pyproject_patch_dependency tzdata:ignore


%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_wheel
# project sphinx makefile tries to set up a venv downloading packages
# from pypi
%if %{with doc}
PYTHONPATH=$PWD/src sphinx-build -M html ./docs ./docs/_build
%endif


%install
%pyproject_install
%pyproject_save_files %{modname} -l


%check
%pyproject_check_import -e dateutil.tz.win -e dateutil.tzwin

%if %{with tests}
# test_tzlocal_local_time_trim_colon fails in Copr only :/
%pytest -W ignore::pytest.PytestUnknownMarkWarning \
  %{?copr_projectname:-k "not test_tzlocal_local_time_trim_colon"}
%endif


%files -n python3-%{modname} -f %{pyproject_files}
%doc NEWS README.rst


%if %{with doc}
%files doc
%license LICENSE
%doc docs/_build/html
%endif


%changelog
%autochangelog
