%global pypi_name cxxheaderparser

Name:           python-%{pypi_name}
Version:        2.2.0
Release:        1%{?dist}
Summary:        Pure Python C++ header parser

License:        BSD-3-Clause 
URL:            https://github.com/robotpy/cxxheaderparser
#Source:         https://files.pythonhosted.org/packages/1e/c3/546f5d26067f412818b353f28037d480c02f21a1d35b1d1248735c0eaabd/cxxheaderparser-2.2.0.tar.gz
Source:         %{pypi_source cxxheaderparser}

BuildArch:      noarch
BuildRequires:  python3-devel

%global _description %{expand:
A pure python C++ header parser that parses C++ headers in a mildly naive
manner that allows it to handle many C++ constructs, including many modern
(C++11 and beyond) features.}

%description %_description

%package -n python3-cxxheaderparser
Summary:        %{summary}

%description -n python3-cxxheaderparser %_description


%prep
%autosetup -p1 -n %{pypi_name}-%{version}


%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_wheel


%install
%pyproject_install

%pyproject_save_files -l cxxheaderparser


%check
%pyproject_verify_license
%pyproject_check_import


%files -n python3-%{pypi_name} -f %{pyproject_files}
%doc README.md


%changelog
* Mon Dec 14 2026 W. Michael Petullo <mike@flyn.org> - 1.0.3-1
- Initial package
