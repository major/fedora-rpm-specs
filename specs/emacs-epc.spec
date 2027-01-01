%global pkg epc

Name:           emacs-%{pkg}
Version:        0.1.1
Release:        17%{?dist}
Summary:        A RPC stack for Emacs Lisp

License:        GPL-3.0-or-later
URL:            https://github.com/kiwanami/%{name}/
Source0:        %{url}/archive/%{version}/%{name}-%{version}.tar.gz
# Fix make-network-process to work with Emacs >= 26
Patch0:         %{name}-0.1.1-asyncness.patch
# Fix EPC errors and their tests, broken by a change in deferred
# (see https://github.com/kiwanami/emacs-epc/commit/94cd36a)
Patch1:         %{name}-0.1.1-epc_error.patch
# Fix removal of disconnected clients with Emacs >= 24.4
Patch2:         %{name}-0.1.1-client_disconnection.patch

BuildRequires:  emacs-nw >= 1:31.1-13
# package-install-file needs the dependencies installed as Emacs packages
BuildRequires:  emacs-package(concurrent)
BuildRequires:  emacs-package(ctable)
Requires:       emacs(bin)%{?_emacs_version: >= %{_emacs_version}}
BuildArch:      noarch

%description
This program is an asynchronous RPC stack for Emacs. Using this RPC stack, the
Emacs can communicate with the peer process smoothly. Because the protocol
employs S-expression encoding and consists of asynchronous communications, the
RPC response is fairly good.


%prep
%autosetup

# Only used for the demos and the Perl implementation of EPC
rm -r demo/ RPC-EPC/
# Images are not worth shipping
rm -r img/


%build


%install
%{_emacs_package_install}

# Shipped as documentation instead
rm $RPM_BUILD_ROOT%{_emacs_sitelispdir}/elpa/%{pkg}-%{version}/readme.md
# Only used by the test suite
rm $RPM_BUILD_ROOT%{_emacs_sitelispdir}/elpa/%{pkg}-%{version}/test-%{pkg}.{el,elc}


%check
emacs --batch -q --no-site-file --no-splash \
    -L $RPM_BUILD_ROOT%{_emacs_sitelispdir}/elpa/%{pkg}-%{version}/ \
    -l test-%{pkg}.el \
    -f cc:test-all


%files
%doc readme.md
%{_emacs_sitelispdir}/elpa/%{pkg}-%{version}/


%changelog
* Sat Dec 05 2026 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.1.1-17
- Switch to the new Emacs packaging guidelines
- Fix EPC errors and their tests, broken by a change in deferred
- Fix removal of disconnected clients with Emacs >= 24.4

* Wed Jul 15 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.1.1-16
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.1.1-15
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Wed Jul 23 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.1.1-14
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Thu Jan 16 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.1.1-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Thu Jul 25 2024 Miroslav Suchý <msuchy@redhat.com> - 0.1.1-12
- convert license to SPDX

* Wed Jul 17 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.1.1-11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Wed Jan 24 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.1.1-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jan 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.1.1-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Wed Jul 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.1.1-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Thu Jan 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.1.1-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Thu Jul 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.1.1-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Thu Jan 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.1.1-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Fri Sep 10 2021 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.1.1-4
- Fix make-network-process to work with Emacs >= 26
- Add tests

* Wed Jul 21 2021 Fedora Release Engineering <releng@fedoraproject.org> - 0.1.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Tue Jan 26 2021 Fedora Release Engineering <releng@fedoraproject.org> - 0.1.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Thu Aug 20 2020 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.1.1-1
- Initial RPM release
