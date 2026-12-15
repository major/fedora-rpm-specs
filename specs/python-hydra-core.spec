%global pypi_name hydra-core
%global proj_name hydra
%bcond tests 1

Name:          python-%{pypi_name}
Version:       1.3.8
Release:       2%{?dist}
Summary:       A framework to elegantly configure complex applications 
License:       MIT
URL:           https://github.com/hydra-ecosystem/%{proj_name}
Source0:       %url/archive/v%{version}.tar.gz#/%{proj_name}-%{version}.tar.gz
# For Fedora specific java locations
Patch0:        hydra-system-antlr4.patch

BuildArch:     noarch
BuildRequires: python3-devel
BuildRequires: antlr4
BuildRequires: java-headless
BuildRequires: python3dist(antlr4-python3-runtime)
# For check
%if %{with tests}
BuildRequires: python3-pytest
%endif

%global _description %{expand:
Hydra is a framework for elegantly configuring complex applications.
}

%description %_description

%package -n     python3-%{pypi_name}
Summary:        %{summary}
Provides:       python3-%{proj_name}

%description -n python3-%{pypi_name} %_description


%prep
%autosetup -p1 -n %{proj_name}-%{version}
# Remove gitignore, update the antlr4 versions for Fedora
find ./ -name .gitignore -delete
sed -i 's/antlr4-python3-runtime==4.9.*/antlr4-python3-runtime>=4.9/' requirements/requirements.txt

%generate_buildrequires
%if 0%{?with_tests}
%pyproject_buildrequires -r
%else
%pyproject_buildrequires
%endif

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l %{proj_name}

%if %{with tests}
%check
%pyproject_check_import
%endif

%files -n python3-%{pypi_name} -f %{pyproject_files}
%doc README.md

%changelog
* Mon Dec 07 2026 Peter Robinson <pbrobinson@fedoraproject.org> - 1.3.8-2
- Packaging updates

* Sun Nov 01 2026 Peter Robinson <pbrobinson@fedoraproject.org> - 1.3.8-1
- Update to 1.3.8, minor spec updates

* Thu Sep 24 2026 Peter Robinson <pbrobinson@fedoraproject.org> - 1.3.7-1
- Update to 1.3.7, update URL, drop redundent dep

* Wed Oct 29 2025 Peter Robinson <pbrobinson@fedoraproject.org> - 1.3.2-1
- Initial package
