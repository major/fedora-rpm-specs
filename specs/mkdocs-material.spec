%global forgeurl https://github.com/squidfunk/mkdocs-material
%bcond bootstrap 0

Name:           mkdocs-material
Version:        9.8.3
Release:        %autorelease
Summary:        Material design theme for MkDocs

License:        MIT
URL:            https://squidfunk.github.io/mkdocs-material
Source:         %{forgeurl}/archive/%{version}/%{name}-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  sed

# These pull in additional dependencies that enable optional features
Recommends:     python3dist(mkdocs-material[git]) = %{version}-%{release}
Recommends:     python3dist(mkdocs-material[imaging]) = %{version}-%{release}
Recommends:     python3dist(mkdocs-material[recommended]) = %{version}-%{release}

%description
This package provides a powerful documentation framework on top of MkDocs.

%if %{with bootstrap}
%pyproject_extras_subpkg -n %{name} imaging
%else
%pyproject_extras_subpkg -n %{name} git,imaging,recommended
%endif

%prep
%autosetup -p1

# Relax version pins
sed -i 's/~=/>=/g' pyproject.toml requirements.txt

%generate_buildrequires
%pyproject_buildrequires %{!?with_bootstrap:-x git,imaging,recommended}

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files material

%check
%pyproject_check_import

export PYTHONPATH="%{buildroot}/%{python3_sitelib}"
mkdocs new testing
pushd testing
mkdocs build --theme material
popd

%files -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
