%global pkg ansible-vault-mode

Name:           emacs-%{pkg}
Version:        0.6.1
Release:        4%{?dist}
Summary:        Minor mode for in place manipulation of ansible-vault

License:        GPL-3.0-or-later
URL:            https://github.com/freehck/%{pkg}
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# Fix the package version, left at 0.6.0 in the header
Patch0:         %{name}-0.6.1-version.patch

BuildRequires:  emacs-nw >= 1:31.1-13
Requires:       ansible-core
Requires:       emacs(bin)%{?_emacs_version: >= %{_emacs_version}}
BuildArch:      noarch

%description
%{summary}.


%prep
%autosetup -n %{pkg}-%{version} -p1


%build


%install
%{_emacs_package_install} ansible-vault.el


%check


%files
%doc README.md
%license LICENSE
%{_emacs_sitelispdir}/elpa/ansible-vault-%{version}/


%changelog
* Sat Dec 05 2026 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.6.1-4
- Switch to the new Emacs packaging guidelines
- Fix the package version seen by Emacs (0.6.1, not 0.6.0)

* Wed Jul 15 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.6.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.6.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Mon Nov 03 2025 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.6.1-1
- Update to 0.6.1

* Wed Jul 23 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sat Jul 12 2025 Mohame El Morabity <melmorabity@fedoraproject.org> - 0.5.3-1
- Update to 0.5.3

* Thu Jan 16 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.2-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Thu Jul 25 2024 Miroslav Suchý <msuchy@redhat.com> - 0.5.2-9
- convert license to SPDX

* Wed Jul 17 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.2-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Wed Jan 24 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.2-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jan 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.2-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Wed Jul 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.2-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Thu Jan 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.2-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Thu Jul 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.2-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Thu Jan 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Fri Nov 23 2021 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.5.2-1
- Update to 0.5.2
- Switch to ansible-core as requirement providing ansible-vault

* Tue Nov 02 2021 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.5.1-1
- Update to 0.5.1

* Sun Oct 17 2021 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.4.2-1
- Update to 0.4.2

* Wed Jul 21 2021 Fedora Release Engineering <releng@fedoraproject.org> - 0.4.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Tue Jan 26 2021 Fedora Release Engineering <releng@fedoraproject.org> - 0.4.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Thu Dec 24 2020 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.4.1-1
- Initial RPM release
