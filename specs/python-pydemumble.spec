%global pypi_name pydemumble

# Have arch-specific dependencies, so cannot build as noarch.
%global debug_package %{nil}

Name:           python-%{pypi_name}
Version:        0.1.3
Release:        1%{?dist}
Summary:        A Python wrapper library for demumble

License:        BSD-3-Clause
URL:            https://github.com/angr/pydemumble
Source:         %{pypi_source pydemumble}

BuildRequires:  python3-devel
BuildRequires:  gcc-c++

%global _description %{expand:
A Python wrapper library for demumble. Demumble is a tool to demangle C++,
Rust, and Swift symbol names.}

%description %_description

%package -n python3-pydemumble
Summary:        %{summary}

%description -n python3-pydemumble %_description


%prep
%autosetup -p1 -n %{pypi_name}-%{version}


%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_wheel


%install
%pyproject_install

%pyproject_save_files pydemumble


%check
%pyproject_check_import


%files -n python3-%{pypi_name} -f %{pyproject_files}
%doc README.md
%license LICENSE


%changelog
* Mon Dec 14 2026 W. Michael Petullo <mike@flyn.org> - 1.0.3-1
- Initial package
