Summary:        Enrich adds few missing features to the wonderful rich library
Name:           python-enrich
Version:        1.3.0
Release:        %autorelease
URL:            https://github.com/pycontribs/enrich
Source:         https://github.com/pycontribs/enrich/archive/refs/tags/v%{version}.tar.gz
License:        MIT
BuildArch:      noarch
Patch0:         0001-Move-reqs-into-pyproject.toml-clean-up-and-simplify-.patch
Patch1:         0002-Follow-PEP639.patch
BuildRequires:  python3-devel
BuildRequires:  python3-pytest
BuildRequires:  python3-pytest-mock
BuildRequires:  python3-rich
BuildRequires:  pyproject-rpm-macros
%global _description %{expand:
rich library functionality with a set of changes that were not accepted
to rich itself.}
%description %{_description}

%package -n python3-enrich
Summary: %summary
%description -n python3-enrich %{_description}

%prep
%autosetup -N -n enrich-%{version}
%autopatch -p1 0
%if 0%{?fedora}
%autopatch -p1 1
%endif

%generate_buildrequires
export SETUPTOOLS_SCM_PRETEND_VERSION=%{version}
%pyproject_buildrequires -r -x test

%build
export SETUPTOOLS_SCM_PRETEND_VERSION=%{version}
%pyproject_wheel

%install
export SETUPTOOLS_SCM_PRETEND_VERSION=%{version}
%pyproject_install
%pyproject_save_files enrich

%check
%pyproject_check_import
%pytest

%files -n python3-enrich
%doc README.md
%license LICENSE
%{python3_sitelib}/enrich/
%{python3_sitelib}/enrich-%{version}.dist-info/

%changelog
%autochangelog
