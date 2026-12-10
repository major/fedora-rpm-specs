# what it's called on pypi
%global srcname Rx
# what it's imported as
%global libname rx
# name of egg info directory
%global eggname %{srcname}
# package name fragment
%global pkgname %{libname}

%global _description \
Rx is a library for composing asynchronous and event-based programs using\
observable collections and LINQ-style query operators in Python.

%bcond_with tests


Name:           python-%{pkgname}
Version:        6.1.1
Release:        %autorelease
Summary:        Reactive Extensions (Rx) for Python
License:        MIT
URL:            https://github.com/ReactiveX/RxPY
# PyPI tarball doesn't have tests
Source0:        %{url}/archive/v%{version}/%{srcname}-%{version}.tar.gz
#Patch0:         import-order.patch

BuildArch:      noarch

%description %{_description}

%package -n python3-%{pkgname}
Summary:        %{summary}
BuildRequires:  python3-coverage
BuildRequires:  python3-devel
BuildRequires:  python3-pytest
BuildRequires:  python3-pytest-asyncio
BuildRequires:  python3-pip
BuildRequires:  python3-hatchling

# The python-reactivex package was introduced by mistake; it duplicates this
# package and was therefore retired for F44. Provide a clean upgrade path,
# https://docs.fedoraproject.org/en-US/packaging-guidelines/#renaming-or-replacing-existing-packages,
# while simultaneously satisfying
# https://docs.fedoraproject.org/en-US/packaging-guidelines/Python/#_provides_for_importable_modules
# since the importable module really is called reactivex.
%py_provides python3-reactivex
Obsoletes:      python3-reactivex < 4.0.4-17

%description -n python3-%{pkgname} %{_description}


%prep
%autosetup -n RxPY-%{version} -p 1

# Ugh.
sed -i s/0.0.0/%{version}/g pyproject.toml

%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_wheel


%install
%pyproject_install

%if %{with tests}
%check
%pyproject_verify_license
%pytest --verbose
%endif


%files -n python3-%{pkgname}
%license LICENSE
%doc README.rst authors.txt CHANGELOG.md
%{python3_sitelib}/reactivex/
%{python3_sitelib}/reactivex-%{version}.dist-info/

%changelog
%autochangelog
