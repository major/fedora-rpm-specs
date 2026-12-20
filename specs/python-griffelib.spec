%bcond_without tests

Name:           python-griffelib
Version:        2.4.1
Release:        %autorelease
Summary:        Python library to extract the structure and signatures of Python programs

License:        MIT AND ISC
URL:            https://github.com/mkdocstrings/griffe
Source:         %{pypi_source griffelib}

BuildSystem:    pyproject
BuildOption(install):  -l griffe
# extras "faster" requires packages not yet in fedora
BuildOption(generate_buildrequires): --extras pypi -g dev

BuildArch:      noarch
BuildRequires:  python3-devel
# Upstream test suite (tests/test_git.py) shells out to git
BuildRequires:  git-core


%global _description %{expand:
Griffe is a Python library that extracts the structure, frame, and skeleton
of Python projects. It parses source code to compute signatures for entire
Python programs, which can be used to generate API documentation or detect
breaking changes in an API.}

%description %_description

%package -n     python3-griffelib
Summary:        %{summary}

%description -n python3-griffelib %_description

%pyproject_extras_subpkg -n python3-griffelib pypi

%check -a
%if %{with tests}
%pytest
%endif

%files -n python3-griffelib -f %{pyproject_files}
%license LICENSE
%doc CHANGELOG.md
%doc README.md

%changelog
%autochangelog
