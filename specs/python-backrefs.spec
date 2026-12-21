# Created by pyp2rpm-3.3.5
%global pypi_name backrefs

Name:           python-%{pypi_name}
Version:        8.3.3
Release:        1%{?dist}
Summary:        A wrapper around re and regex that adds additional back references

License:        MIT
URL:            https://github.com/facelessuser/backrefs
Source0:        %{pypi_source %{pypi_name} %{version}}

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(regex)
BuildRequires:  python3dist(setuptools)

%description
Backrefs is a wrapper around Python's built-in Re and the 3rd party Regex
library. Backrefs adds various additional back references (and a couple other
features) that are known to some regular expression engines, but not to
Python's Re and/or Regex. The supported back references actually vary depending
on the regular expression engine being used as the engine may already have
support for some.

%package -n     python3-%{pypi_name}
Summary:        %{summary}

%description -n python3-%{pypi_name}
Backrefs is a wrapper around Python's built-in Re and the 3rd party Regex
library. Backrefs adds various additional back references (and a couple other
features) that are known to some regular expression engines, but not to
Python's Re and/or Regex. The supported back references actually vary depending
on the regular expression engine being used as the engine may already have
support for some.

%{?python_extras_subpkg:%python_extras_subpkg -n python3-%{pypi_name} -i %{python3_sitelib}/%{pypi_name}-%{version}.dist-info extras}

%prep
%autosetup -p1 -n %{pypi_name}-%{version}

%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_verify_license
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files %{pypi_name}

%check
%pyproject_check_import
py.test-3

%files -n python3-%{pypi_name} -f %{pyproject_files}
%license LICENSE.md
%doc README.md

%changelog
* Sun Dec 20 2026 Parag Nemade <pnemade AT redhat DOT com> - 8.3.3-1
- Update to 8.3.3 version (#2603666)

* Tue Dec 15 2026 Parag Nemade <pnemade AT redhat DOT com> - 8.3.2-1
- Update to 8.3.2 version (#2597689)

* Mon Nov 23 2026 Parag Nemade <pnemade AT redhat DOT com> - 8.3.1-1
- Update to 8.3.1 version (#2578253)

* Tue Nov 17 2026 Parag Nemade <pnemade AT redhat DOT com> - 8.3-1
- Update to 8.3 version (#2571744)

* Tue Nov 10 2026 Parag Nemade <pnemade AT redhat DOT com> - 8.2-1
- Update to 8.2 version (#2565887)

* Thu Oct 15 2026 Parag Nemade <pnemade AT redhat DOT com> - 8.1-1
- Update to 8.1 version (#2548987)

* Wed Aug 26 2026 Parag Nemade <pnemade AT redhat DOT com> - 8.0-1
- Update to 8.0 version (#2520176)

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 7.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Wed Jun 03 2026 Python Maint <python-maint@redhat.com> - 7.0-2
- Rebuilt for Python 3.15

* Tue May 19 2026 Parag Nemade <pnemade AT redhat DOT com> - 7.0-1
- Update to 7.0 version (#2463518)

* Sun Apr 26 2026 Lumír Balhar <lbalhar@redhat.com> - 6.2-2
- Fix indicpositionalcategory alias mismatch with Unicode 17+ (Python 3.15)

* Tue Feb 24 2026 Parag Nemade <pnemade AT redhat DOT com> - 6.2-1
- Update to 6.2 version (#2440268)

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 6.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Thu Nov 20 2025 Parag Nemade <pnemade AT redhat DOT com> - 6.1-1
- Update to 6.1 version (#2415192)

* Fri Sep 19 2025 Python Maint <python-maint@redhat.com> - 6.0.1-3
- Rebuilt for Python 3.14.0rc3 bytecode

* Fri Aug 15 2025 Python Maint <python-maint@redhat.com> - 6.0.1-2
- Rebuilt for Python 3.14.0rc2 bytecode

* Thu Jul 31 2025 Parag Nemade <pnemade AT redhat DOT com> - 6.0.1-1
- Update to 6.0.1 version (#2384263)

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 5.8-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Mon Jun 02 2025 Python Maint <python-maint@redhat.com> - 5.8-2
- Rebuilt for Python 3.14

* Sat Mar 01 2025 Parag Nemade <pnemade AT redhat DOT com> - 5.8-1
- Update to 5.8 version (#2347547)

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 5.7.post1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.7.post1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Thu Jun 27 2024 Parag Nemade <pnemade AT redhat DOT com> - 5.7.post1-1
- Update to 5.7 version (#2292899)

* Fri Jun 07 2024 Python Maint <python-maint@redhat.com> - 5.5.1-4
- Rebuilt for Python 3.13

* Fri Jan 26 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.5.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.5.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Thu Sep 07 2023 Parag Nemade <pnemade AT redhat DOT com> - 5.5.1-1
- Update to 5.5.1 version (#2236355)

* Fri Jul 21 2023 Parag Nemade <pnemade AT redhat DOT com> - 5.5-3
- Mark this as SPDX license expression converted

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 5.5-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Tue Jun 20 2023 Parag Nemade <pnemade AT redhat DOT com> - 5.5-1
- Update to 5.5 version (#2215535)

* Tue Jun 13 2023 Python Maint <python-maint@redhat.com> - 5.4-3
- Rebuilt for Python 3.12

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 5.4-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Thu Nov 10 2022 Parag Nemade <pnemade AT redhat DOT com> - 5.4-1
- Update to 5.4 version (#2138355)

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 5.3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Thu Jul 07 2022 Parag Nemade <pnemade AT redhat DOT com> - 5.3-1
- Update to 5.3.0

* Mon Jun 13 2022 Python Maint <python-maint@redhat.com> - 5.0.1-9
- Rebuilt for Python 3.11

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 5.0.1-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Fri Jul 23 2021 Fedora Release Engineering <releng@fedoraproject.org> - 5.0.1-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Fri Jun 04 2021 Python Maint <python-maint@redhat.com> - 5.0.1-6
- Rebuilt for Python 3.10

* Thu Mar 04 2021 Parag Nemade <pnemade AT redhat DOT com> - 5.0.1-5
- Drop some docs files which are not needed (rh#1929991)

* Wed Feb 24 2021 Parag Nemade <pnemade AT redhat DOT com> - 5.0.1-4
- Drop Requires: on (backrefs[extras])

* Wed Feb 24 2021 Parag Nemade <pnemade AT redhat DOT com> - 5.0.1-3
- Simplify URL: tag usage
- Drop unnecessary egg-info removal
- Use python-extras guidelines to provide python3.Xdist(backrefs[extras])

* Sat Feb 20 2021 Parag Nemade <pnemade AT redhat DOT com> - 5.0.1-2
- Change Source to github to use tests

* Thu Feb 18 2021 Parag Nemade <pnemade AT redhat DOT com> - 5.0.1-1
- Initial package.
