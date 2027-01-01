%global pkg deferred
%global concurrent_version 0.5.0

Name:           emacs-%{pkg}
Version:        0.5.1
Release:        16%{?dist}
Summary:        Simple asynchronous functions for Emacs Lisp

License:        GPL-3.0-or-later
URL:            https://github.com/kiwanami/%{name}/
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# Fix deferred:process-shell with arguments (since Emacs 28, see also
# https://github.com/kiwanami/emacs-deferred/pull/59)
Patch0:         %{name}-0.5.1-process_shell.patch

BuildRequires:  emacs-nw >= 1:31.1-13
Requires:       emacs(bin)%{?_emacs_version: >= %{_emacs_version}}
Obsoletes:      emacs-deferred < 0.5.1-16
BuildArch:      noarch

%description
deferred.el provides facilities to manage asynchronous tasks.


%package -n emacs-concurrent
Summary:        Concurrent utility functions for Emacs Lisp
Requires:       emacs-%{pkg} = %{version}-%{release}
Requires:       emacs(bin)%{?_emacs_version: >= %{_emacs_version}}
Obsoletes:      emacs-deferred < 0.5.1-16

%description -n emacs-concurrent
concurrent.el is a higher level library for asynchronous tasks, based on
deferred.el.
It is inspired by libraries of other environments and concurrent programming
models. It has following facilities: pseud-thread, generator, semaphore,
dataflow variables and event management.


%prep
%autosetup -p1


%build


%install
# The rest of the source tree is only used for development and tests
%{_emacs_package_install} %{pkg}.el
%{_emacs_package_install} concurrent.el


%check


%files
%doc README.markdown
%license LICENSE
%{_emacs_sitelispdir}/elpa/%{pkg}-%{version}/

%files -n emacs-concurrent
%doc README-concurrent.markdown
%{_emacs_sitelispdir}/elpa/concurrent-%{concurrent_version}/


%changelog
* Sat Dec 05 2026 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.5.1-16
- Switch to the new Emacs packaging guidelines
- Split concurrent.el into emacs-concurrent
- Ship the license file
- Fix deferred:process-shell with arguments on Emacs 28 and later

* Wed Jul 15 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.1-15
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.1-14
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Wed Jul 23 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.1-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Thu Jan 16 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.1-12
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Thu Jul 25 2024 Miroslav Suchý <msuchy@redhat.com> - 0.5.1-11
- convert license to SPDX

* Wed Jul 17 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.1-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Wed Jan 24 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.1-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jan 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.1-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Wed Jul 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.1-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Thu Jan 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.1-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Thu Jul 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.1-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Thu Jan 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.1-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Wed Jul 21 2021 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Tue Jan 26 2021 Fedora Release Engineering <releng@fedoraproject.org> - 0.5.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Mon Aug 31 2020 Mohamed El Morabity <melmorabity@fedoraproject.org> - 0.5.1-1
- Initial RPM release
