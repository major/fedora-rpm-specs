# Break a python-ulid → pydantic-extra-types → fastapi → sqlmodel → python-ulid
# dependency cycle.
%bcond bootstrap 0
# Without this, we can’t run the sqlalchemy tests.
%bcond sqlmodel %{without bootstrap}

# Note that this is https://pypi.org/project/python-ulid/; the canonical
# project name ulid, https://pypi.org/project/ulid/, belongs to a different and
# apparently defunct project. See
#   https://docs.fedoraproject.org/en-US/packaging-guidelines/Python/#_library_naming
# and the issue filed upstream:
#   Possible confusion with the "ulid" package
#   https://github.com/mdomke/python-ulid/issues/13
Name:           python-python-ulid
Version:        4.2.0
Release:        %autorelease
Summary:        Universally unique lexicographically sortable identifier

# SPDX
License:        MIT
URL:            https://github.com/mdomke/python-ulid
Source0:        %{url}/archive/%{version}/python-ulid-%{version}.tar.gz
# Man pages hand-written for Fedora in groff_man(7) format based on --help
Source10:       ulid.1
Source11:       ulid-build.1
Source12:       ulid-show.1

BuildSystem:    pyproject
BuildOption(generate_buildrequires): --extras pydantic,sqlalchemy
BuildOption(install): --assert-license ulid

BuildArch:      noarch

# Test dependencies are defined in the “dev” dependency group, which has tight
# version pins and includes coverage tools and other unwanted dependencies; it
# is easier to maintain a manual list.
BuildRequires:  %{py3_dist freezegun}
BuildRequires:  %{py3_dist pytest}
%if %{with sqlmodel}
BuildRequires:  %{py3_dist sqlmodel}
%endif

%global common_description %{expand:
A ULID is a universally unique lexicographically sortable identifier. It is

  * 128-bit compatible with UUID
  * 1.21e+24 unique ULIDs per millisecond
  * Lexicographically sortable!
  * Canonically encoded as a 26 character string, as opposed to the 36
    character UUID
  * Uses Crockford’s base32 for better efficiency and readability (5 bits per
    character)
  * Case insensitive
  * No special characters (URL safe)
  * Monotonic sort order (correctly detects and handles the same millisecond)

For more information have a look at the original specification,
https://github.com/alizain/ulid#specification.}

%description %{common_description}


%package -n python3-python-ulid
Summary:        %{summary}

# https://docs.fedoraproject.org/en-US/packaging-guidelines/Python/#_provides_for_importable_modules
%py_provides python3-ulid

%description -n python3-python-ulid %{common_description}


%pyproject_extras_subpkg --name python3-python-ulid pydantic sqlalchemy


%generate_buildrequires -p
export SETUPTOOLS_SCM_PRETEND_VERSION='%{version}'


%build -p
export SETUPTOOLS_SCM_PRETEND_VERSION='%{version}'


%install -a
install -D --preserve-timestamps --mode 0644 \
    --target '%{buildroot}%{_mandir}/man1' \
    '%{SOURCE10}' '%{SOURCE11}' '%{SOURCE12}'


%check -a
%pyproject_verify_license
%if %{without sqlmodel}
x="${x-} --ignore=tests/test_sqlalchemy.py"
%endif
%pytest ${x-} --verbose


%files -n python3-python-ulid -f %{pyproject_files}
%doc CHANGELOG.rst
%doc README.rst
%{_bindir}/ulid
%{_mandir}/man1/ulid{,-*}.1*


%changelog
%autochangelog
