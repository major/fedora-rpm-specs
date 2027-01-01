%global pkg ansible

Name:           emacs-%{pkg}
Version:        0.4.3
Release:        3%{?dist}
Summary:        Ansible minor mode

License:        GPL-2.0-or-later
URL:            https://gitlab.com/%{name}/%{name}
Source0:        %{url}/-/archive/%{version}/%{name}-%{version}.tar.gz
# Fix the package version, left at 0.4.1 in the header since 0.4.2
Patch0:         %{name}-0.4.3-version.patch

BuildRequires:  emacs-nw >= 1:31.1-13
# package-install-file needs the dependencies installed as Emacs packages
BuildRequires:  emacs-package(f)
BuildRequires:  emacs-package(s)
Requires:       emacs(bin)%{?_emacs_version: >= %{_emacs_version}}
# Provides ansible-vault, used to encrypt and decrypt files
Recommends:     ansible-core
BuildArch:      noarch

%description
%{summary}.


%prep
%autosetup -p1

# Only used to develop ansible.el and regenerate its dictionary and snippets
rm -r .gitignore lib/


%build


%install
%{_emacs_package_install}

# Shipped as documentation and license instead
rm $RPM_BUILD_ROOT%{_emacs_sitelispdir}/elpa/%{pkg}-%{version}/{CHANGELOG.md,LICENSE,README.md}


%check


%files
%doc CHANGELOG.md README.md
%license LICENSE
%{_emacs_sitelispdir}/elpa/%{pkg}-%{version}/


%changelog
* Sat Dec 05 2026 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.4.3-3
- Switch to the new Emacs packaging guidelines
- Fix the package version seen by Emacs (0.4.3, not 0.4.1)
- Recommend ansible-core, needed to encrypt and decrypt files

* Wed Jul 15 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.4.3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Sat Jun 27 2026 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.4.3-1
- Update to 0.4.3

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.4.2-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Wed Jul 23 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.4.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sat Jul 12 2025 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.4.2-1
- Update to 0.4.2

* Sat Jan 25 2025 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.4.0-1
- Update to 0.4.0

* Thu Jan 16 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.2-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Thu Jul 25 2024 Miroslav Suchý <msuchy@redhat.com> - 0.3.2-12
- convert license to SPDX

* Wed Jul 17 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.2-11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Wed Jan 24 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.2-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jan 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.2-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Wed Jul 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.2-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Thu Jan 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.2-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Thu Jul 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.2-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Thu Jan 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.2-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Sat Sep 04 2021 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.3.2-4
- Update ansible-init.el

* Wed Jul 21 2021 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.2-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Tue Jan 26 2021 Fedora Release Engineering <releng@fedoraproject.org> - 0.3.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Sun Jan  3 2021 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.3.2-1
- Update to 0.3.2

* Tue Sep 01 2020 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.3.1-1
- Update to 0.3.1

* Thu Aug 20 2020 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.3.0-1
- Initial RPM release
