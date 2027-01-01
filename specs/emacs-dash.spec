%global pkg dash

Name:           emacs-%{pkg}
Version:        2.20.0
Release:        5%{?dist}
Summary:        A modern list library for Emacs

# dash.el: GPL-3.0-or-later
# dash.info: GFDL-1.3-invariants-or-later
License:        GPL-3.0-or-later AND GFDL-1.3-invariants-or-later
URL:            https://github.com/magnars/%{pkg}.el/
Source0:        https://elpa.gnu.org/packages/%{pkg}-%{version}.tar.lz

BuildArch:      noarch
BuildRequires:  emacs-nw >= 1:31.1-13
BuildRequires:  lzip
Requires:       emacs(bin)%{?_emacs_version: >= %{_emacs_version}}

%description
%{summary}.


%prep
%autosetup -n %{pkg}-%{version}

# Only used to develop and test dash
rm -r .github/ .dir-locals.el .elpaignore Cask Makefile
# Only used to regenerate README.md and dash.info, both prebuilt
rm -r doc/ dash-template.texi %{pkg}.texi readme-template.md
# Obsolete since dash 2.18.0, and never installed by earlier builds
rm %{pkg}-functional.el
# Images are not worth shipping
rm rainbow-dash.png


%build


%install
%{_emacs_package_install}

# Shipped as documentation and license instead
rm $RPM_BUILD_ROOT%{_emacs_sitelispdir}/elpa/%{pkg}-%{version}/{LICENSE,NEWS.md,README.md}


%check


%files
%doc NEWS.md README.md
%license LICENSE
%{_emacs_sitelispdir}/elpa/%{pkg}-%{version}/


%changelog
* Sat Dec 05 2026 Mohamed El Morabity <melmorabity@fedoraproject.org> - 2.20.0-5
- Switch to the new Emacs packaging guidelines
- Ship the Info manual (GFDL-1.3-invariants-or-later)

* Wed Jul 15 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.20.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.20.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Wed Jul 23 2025 Fedora Release Engineering <releng@fedoraproject.org> - 2.20.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sat Jul 12 2025 Mohame El Morabity <melmorabity@fedoraproject.org> - 2.20.0-1
- Update to 2.20.0

* Thu Jan 16 2025 Fedora Release Engineering <releng@fedoraproject.org> - 2.19.1-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Thu Jul 25 2024 Miroslav Suchý <msuchy@redhat.com> - 2.19.1-9
- convert license to SPDX

* Wed Jul 17 2024 Fedora Release Engineering <releng@fedoraproject.org> - 2.19.1-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Wed Jan 24 2024 Fedora Release Engineering <releng@fedoraproject.org> - 2.19.1-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jan 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 2.19.1-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Wed Jul 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 2.19.1-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Thu Jan 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 2.19.1-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Thu Jul 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 2.19.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Thu Jan 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 2.19.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Sat Sep 04 2021 Mohamed El Morabity <melmorabity@fedoraproject.org> - 2.19.1-1
- Update to 2.19.1

* Wed Jul 21 2021 Fedora Release Engineering <releng@fedoraproject.org> - 2.19.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Sun Jul 11 2021 Mohamed El Morabity <melmorabity@fedoraproject.org> - 2.19.0-1
- Update to 2.19.0

* Sun Mar 21 2021 Mohamed El Morabity <melmorabity@fedoraproject.org> - 2.18.1-1
- Update to 2.18.1

* Tue Feb 16 2021 Mohamed El Morabity <melmorabity@fedoraproject.org> - 2.18.0-1
- Update to 2.18.0

* Tue Jan 26 2021 Fedora Release Engineering <releng@fedoraproject.org> - 2.17.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Thu Aug 20 2020 Mohamed El Morabity <melmorabity@fedoraproject.org> - 2.17.0-1
- Initial RPM release
