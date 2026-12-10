Name:           python-kanboard
Version:        1.1.8
Release:        3%{?dist}
Summary:        Client library for Kanboard API

License:        MIT
URL:            https://github.com/kanboard/python-api-client
Source0:        %{url}/archive/refs/tags/%{version}.tar.gz


BuildArch:      noarch
BuildRequires:  python3-devel

%global _description %{expand:
Kanboard is project management software that focuses on the Kanban
methodology.

This package provides client library for Kanboard API.
}

%description %_description

%package -n python3-kanboard
Summary:        %{summary}

%description -n python3-kanboard %_description


%prep
%autosetup -p1 -n python-api-client-%{version}


%generate_buildrequires
%pyproject_buildrequires -r


%build
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files kanboard


%check
%pyproject_verify_license
%{python3} -m unittest


%files -n python3-kanboard -f %{pyproject_files}
%doc README.rst
%doc LICENSE


%changelog
* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.8-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Wed Jun 03 2026 Python Maint <python-maint@redhat.com> - 1.1.8-2
- Rebuilt for Python 3.15

* Sat Apr 11 2026 Alois Mahdal <n9042e84@vornet.cz> - 1.1.8-1
- Update to 1.1.8 (close RHBZ#2451137)

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.7-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Sep 19 2025 Python Maint <python-maint@redhat.com> - 1.1.7-5
- Rebuilt for Python 3.14.0rc3 bytecode

* Fri Aug 15 2025 Python Maint <python-maint@redhat.com> - 1.1.7-4
- Rebuilt for Python 3.14.0rc2 bytecode

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.7-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Mon Jun 02 2025 Python Maint <python-maint@redhat.com> - 1.1.7-2
- Rebuilt for Python 3.14

* Sat May 24 2025 Alois Mahdal <n9042e84@vornet.cz> - 1.1.7-1
- Update to 1.1.7 (close RHBZ#2367032)

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.6-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Fri Dec 13 2024 Alois Mahdal <n9042e84@vornet.cz> - 1.1.6-1
- Update to 1.1.6 (close RHBZ#2331054)

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.5-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Fri Jun 07 2024 Python Maint <python-maint@redhat.com> - 1.1.5-6
- Rebuilt for Python 3.13

* Fri Jan 26 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.5-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Mon Jan 22 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.5-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.5-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Tue Jun 13 2023 Python Maint <python-maint@redhat.com> - 1.1.5-2
- Rebuilt for Python 3.12

* Tue Feb 14 2023 Alois Mahdal <n9042e84@vornet.cz> - 1.1.5-1
- Update to 1.1.5 (close RHBZ#2169228)

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.4-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Mon Aug 15 2022 Alois Mahdal <n9042e84@vornet.cz> - 1.1.4-1
- Update to 1.1.4 (close RHBZ#2117947)

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.3-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Mon Jun 13 2022 Python Maint <python-maint@redhat.com> - 1.1.3-3
- Rebuilt for Python 3.11

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild


* Fri Jan 14 2022 Alois Mahdal <n9042e84@vornet.cz> - 1.1.3-1
- initial packaging
