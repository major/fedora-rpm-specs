%global pypi_name pyforgejo

Name:           python-%{pypi_name}
Version:        2.0.7
Release:        3%{?dist}
Summary:        A client library for accessing the Forgejo API

License:        MIT

URL:            https://codeberg.org/harabat/pyforgejo
Source0:        %{pypi_source %pypi_name}

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  python3dist(setuptools)

%description
A client library for accessing the Forgejo API

%package -n     python3-%{pypi_name}
Summary:        %{summary}
%{?python_provide:%python_provide python3-%{pypi_name}}

%description -n python3-%{pypi_name}
A client library for accessing the Forgejo API

%prep
%autosetup -n %{pypi_name}-%{version} -p0

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install

%pyproject_save_files %pypi_name -L

%check
%pyproject_verify_license
%pyproject_check_import

%files -n python3-%{pypi_name} -f %{pyproject_files}
%doc README.md
%license LICENSE

%changelog
* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.7-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Thu Jun 04 2026 Python Maint <python-maint@redhat.com> - 2.0.7-2
- Rebuilt for Python 3.15

* Tue Mar 03 2026 Packit <hello@packit.dev> - 2.0.7-1
- Update to version 2.0.7
- Resolves: rhbz#2444295

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.5-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Mon Sep 29 2025 Packit <hello@packit.dev> - 2.0.5-1
- Update to version 2.0.5
- Resolves: rhbz#2400153

* Fri Sep 19 2025 Python Maint <python-maint@redhat.com> - 2.0.4-5
- Rebuilt for Python 3.14.0rc3 bytecode

* Fri Aug 15 2025 Python Maint <python-maint@redhat.com> - 2.0.4-4
- Rebuilt for Python 3.14.0rc2 bytecode

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.4-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sun Jun 22 2025 Python Maint <python-maint@redhat.com> - 2.0.4-2
- Rebuilt for Python 3.14

* Tue May 06 2025 Packit <hello@packit.dev> - 2.0.4-1
- Update to version 2.0.4
- Resolves: rhbz#2364430

* Tue Apr 29 2025 Packit <hello@packit.dev> - 2.0.3-1
- Update to version 2.0.3
- Resolves: rhbz#2360670

* Thu Apr 17 2025 Packit <hello@packit.dev> - 2.0.2-1
- Update to version 2.0.2
- Resolves: rhbz#2360670

* Thu Apr 10 2025 Packit <hello@packit.dev> - 2.0.1-1
- Update to version 2.0.1

* Mon Feb 24 2025 Gwyn Ciesla <gwync@protonmail.com> - 2.0.0-1
- 2.0.0

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.0.2-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Thu Oct 24 2024 Gwyn Ciesla <gwync@protonmail.com> - 1.0.2-2
- Relax httpx pin

* Wed Mar 06 2024 Gwyn Ciesla <gwync@protonmail.com> - 1.0.2-1
- Initial package.
