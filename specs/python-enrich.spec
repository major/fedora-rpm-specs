Summary:        Enrich adds few missing features to the wonderful rich library
Name:           python-enrich
Version:        1.3.0
Release:        %autorelease
URL:            https://github.com/pycontribs/enrich
Source:         https://github.com/pycontribs/enrich/archive/refs/tags/v%{version}.tar.gz
License:        MIT
BuildArch:      noarch
# Fix pyproject.toml and pytest setup
Patch:          python-enrich-1.3.0-pytest.patch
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
%autosetup -p1 -n enrich-%{version}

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
