# Created by pyp2rpm-3.3.10

Name:           python-xapian-haystack
Version:        4.0.0
Release:        4%{?dist}
Summary:        A Xapian backend for Haystack

License:        GPL-2.0-or-later
URL:            https://github.com/notanumber/xapian-haystack
Source0:        %{url}/archive/%{version}/xapian-haystack-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel

%global _description %{expand:
Xapian backend for Django-Haystack}

%description %_description

%package -n     python3-xapian-haystack
Summary:        %{summary}

Requires:       python3-xapian >= 1.4
%description -n python3-xapian-haystack %_description

%prep
%autosetup -n xapian-haystack-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install

%files -n python3-xapian-haystack
%license LICENSE
%doc README.rst
%pycached %{python3_sitelib}/xapian_backend.py
%{python3_sitelib}/xapian_haystack-%{version}.dist-info/

%changelog
* Thu Dec 07 2026 Michal Konecny <zlopez@fedoraproject.org> - 4.0.0-4
- Update license to match the upstream
- Resolves: rhbz#2588562

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 4.0.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Thu Jun 04 2026 Python Maint <python-maint@redhat.com> - 4.0.0-2
- Rebuilt for Python 3.15

* Thu Apr 09 2026 Michal Konecny <mkonecny@redhat.com> - 4.0.0-1
- Update to version 4.0.0
- Resolves: rhbz#2454753

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 3.1.0-11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Sep 19 2025 Python Maint <python-maint@redhat.com> - 3.1.0-10
- Rebuilt for Python 3.14.0rc3 bytecode

* Fri Aug 15 2025 Python Maint <python-maint@redhat.com> - 3.1.0-9
- Rebuilt for Python 3.14.0rc2 bytecode

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 3.1.0-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Tue Jun 03 2025 Python Maint <python-maint@redhat.com> - 3.1.0-7
- Rebuilt for Python 3.14

* Wed Jan 22 2025 Michal Konecny <mkonecny@redhat.com> - 3.1.0-6
- Fix the missing auto generated dependencies

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 3.1.0-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Tue Oct 8 2024 Michal Konecny <mkonecny@redhat.com> - 3.1.0-4
- Update spec file based on python packaging guidelines for Fedora

* Thu Oct 3 2024 Michal Konecny <mkonecny@redhat.com> - 3.1.0-3
- Change requires for xapian-bindings

* Thu Sep 19 2024 Michal Konecny <mkonecny@redhat.com> - 3.1.0-2
- Add missing dependencies

* Wed Sep 18 2024 mockbuilder - 3.1.0-1
- Initial package.
