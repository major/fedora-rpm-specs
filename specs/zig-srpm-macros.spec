Name:           zig-srpm-macros
Version:        1
Release:        10%{?dist}
Summary:        SRPM macros required for Zig packages

License:        MIT

Source0:        macros.zig-srpm
Source100:      LICENSE

BuildArch:      noarch

Requires:       rpm

%description
%{summary}

%prep
%autosetup -c -T
cp -a %{sources} .

%install
mkdir -p %{buildroot}%{_rpmmacrodir}
install -pm 644 macros.* %{buildroot}%{_rpmmacrodir}/

%files
%license LICENSE
%{_rpmmacrodir}/macros.zig-srpm

%changelog
* Wed Dec 02 2026 Rénich Bon Ćirić <renich@evalinux.com> - 1-10
- Add ppc64le to %%zig_arches on Fedora
- Use %%{x86_64} and %%{arm64} arch macros in %%zig_arches

* Fri Jul 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Sun Jan 04 2026 Jan200101 <sentrycraft123@gmail.com> - 1-7
- correct macro definition to only use macros

* Sun Jan 04 2026 Jan200101 <sentrycraft123@gmail.com> - 1-6
- limit build architectures on EPEL

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sun Jan 19 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Sat Jul 20 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Sat Jan 27 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Tue Oct 24 2023 Jan Drögehoff <sentrycraft123@gmail.com> - 1-1
- Initial spec
