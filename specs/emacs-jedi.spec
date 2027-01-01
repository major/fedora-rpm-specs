%global pkg jedi

%global commit 94a031d54c55d22aa36ad557f45c972cb3f5833b
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global commitdate 20250602
# jedi.el and jedi-core.el have their own versions, which name their elpa directories
%global jedi_version 0.2.8
%global jedi_core_version 0.3.0

Name:           emacs-%{pkg}
Version:        0.3.0~%{commitdate}git%{shortcommit}
Release:        3%{?dist}
Summary:        Python auto-completion for Emacs

License:        GPL-3.0-or-later
URL:            https://tkf.github.io/%{name}/
Source0:        https://github.com/tkf/%{name}/archive/%{commit}/%{name}-%{shortcommit}.tar.gz
# Remove useless dependency on argparse module (in Python standard library)
Patch0:         %{name}-0.3.0-python_requires.patch
# Invoke system jediepcserver
Patch1:         %{name}-0.2.8-jediepcserver.patch
# Fix tests with Python 3.15
Patch2:         %{name}-0.3.0-python-3.15_tests.patch

BuildRequires:  emacs-nw >= 1:31.1-13
# package-install-file needs the dependencies installed as Emacs packages
BuildRequires:  emacs-package(auto-complete)
BuildRequires:  emacs-package(epc)
BuildRequires:  emacs-package(python-environment)
BuildRequires:  python3-devel
Requires:       emacs(bin)%{?_emacs_version: >= %{_emacs_version}}
BuildArch:      noarch

%description
Jedi.el is a Python auto-completion package for Emacs. It aims at helping your
Python coding in a non-destructive way. It also helps you to find information
about Python objects, such as docstring, function arguments and code location.


%package -n emacs-jedi-core
Summary:        Common code of Jedi.el and company-jedi.el
Requires:       emacs(bin)%{?_emacs_version: >= %{_emacs_version}}
Requires:       %{py3_dist jediepcserver}

%description -n emacs-jedi-core
jedi-core.el is the code shared by Jedi.el and company-jedi.el. It runs the
Jedi EPC server and talks to it.


%package -n python3-jediepcserver
Summary:        Jedi EPC server
Provides:       jediepcserver = %{version}-%{release}

%description -n python3-jediepcserver
%{summary}.


%prep
%autosetup -n %{name}-%{commit}

# Remove shebang
sed -i.orig -e 1d jediepcserver.py && \
touch -r jediepcserver.py.orig jediepcserver.py && \
rm jediepcserver.py.orig


%generate_buildrequires
%pyproject_buildrequires -t


%build
%pyproject_wheel


%install
# The rest of the source tree is only used for development and tests
%{_emacs_package_install} %{pkg}-core.el
%{_emacs_package_install} %{pkg}.el

# jedi:install-server installs the Jedi EPC server from jedi-core.el's directory
install -pm 0644 setup.py -t $RPM_BUILD_ROOT%{_emacs_sitelispdir}/elpa/%{pkg}-core-%{jedi_core_version}/
ln -s %{python3_sitelib}/jediepcserver.py $RPM_BUILD_ROOT%{_emacs_sitelispdir}/elpa/%{pkg}-core-%{jedi_core_version}/jediepcserver.py

%pyproject_install
%pyproject_save_files jediepcserver


%check
# This test downloads packages from PyPI
export PYTEST_ADDOPTS="--deselect=test_jediepcserver.py::test_epc_server_runs_fine_in_virtualenv"
%tox


%files
%doc CONTRIBUTING.md README.rst
%{_emacs_sitelispdir}/elpa/%{pkg}-%{jedi_version}/

%files -n emacs-jedi-core
%{_emacs_sitelispdir}/elpa/%{pkg}-core-%{jedi_core_version}/


%files -n python3-jediepcserver -f %{pyproject_files}
%{_bindir}/jediepcserver


%changelog
* Sat Dec 05 2026 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.3.0~20250602git94a031d-3
- Switch to the new Emacs packaging guidelines
- Split jedi-core.el into emacs-jedi-core

* Wed Jul 15 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.0~20250602git94a031d-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jun 26 2026 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.3.0~20250602git94a031d-1
- Update to latest snapshot

* Wed Jun 03 2026 Python Maint <python-maint@redhat.com> - 0.3.0-0.19.20210503gite942a0e
- Rebuilt for Python 3.15

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.0-0.18.20210503gite942a0e
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Sep 19 2025 Python Maint <python-maint@redhat.com> - 0.3.0-0.17.20210503gite942a0e
- Rebuilt for Python 3.14.0rc3 bytecode

* Fri Aug 15 2025 Python Maint <python-maint@redhat.com> - 0.3.0-0.16.20210503gite942a0e
- Rebuilt for Python 3.14.0rc2 bytecode

* Wed Jul 23 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.0-0.15.20210503gite942a0e
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Thu Jun 19 2025 Python Maint <python-maint@redhat.com> - 0.3.0-0.14.20210503gite942a0e
- Rebuilt for Python 3.14

* Thu Jan 16 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.0-0.13.20210503gite942a0e
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Thu Jul 25 2024 Miroslav Suchý <msuchy@redhat.com> - 0.3.0-0.12.20210503gite942a0e
- convert license to SPDX

* Wed Jul 17 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.0-0.11.20210503gite942a0e
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Fri Jun 07 2024 Python Maint <python-maint@redhat.com> - 0.3.0-0.10.20210503gite942a0e
- Rebuilt for Python 3.13

* Wed Jan 24 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.0-0.9.20210503gite942a0e
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jan 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.0-0.8.20210503gite942a0e
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Wed Jul 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.0-0.7.20210503gite942a0e
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Wed Jun 14 2023 Python Maint <python-maint@redhat.com> - 0.3.0-0.6.20210503gite942a0e
- Rebuilt for Python 3.12

* Thu Jan 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.0-0.5.20210503gite942a0e
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Thu Jul 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.0-0.4.20210503gite942a0e
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Mon Jun 13 2022 Python Maint <python-maint@redhat.com> - 0.3.0-0.3.20210503gite942a0e
- Rebuilt for Python 3.11

* Thu Jan 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.0-0.2.20210503gite942a0e
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Sat Sep 11 2021 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.3.0-0.1.20210503gite942a0e
- Update to latest snapshot (for jedi >= 0.18 support)

* Sat Sep 11 2021 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.2.8-5
- Add Python tests
- Update autostart file

* Wed Jul 21 2021 Fedora Release Engineering <releng@fedoraproject.org> - 0.2.8-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Fri Jun 04 2021 Python Maint <python-maint@redhat.com> - 0.2.8-3
- Rebuilt for Python 3.10

* Tue Jan 26 2021 Fedora Release Engineering <releng@fedoraproject.org> - 0.2.8-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Tue Sep 01 2020 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.2.8-1
- Initial RPM release
