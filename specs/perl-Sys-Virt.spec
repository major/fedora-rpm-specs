Name:           perl-Sys-Virt
Version:        12.10.0
Release:        1%{?dist}
Summary:        Represent and manage a libvirt hypervisor connection
License:        GPL-2.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/release/Sys-Virt
Source0:        https://cpan.metacpan.org/authors/id/D/DA/DANBERR/Sys-Virt-v%{version}.tar.gz
# Build
BuildRequires:  coreutils
BuildRequires:  findutils
BuildRequires:  gcc
BuildRequires:  git-core
BuildRequires:  libvirt-devel >= %{version}
BuildRequires:  perl-devel
%if 0%{?fedora} || 0%{?rhel} > 7
BuildRequires:  perl-generators
BuildRequires:  perl-interpreter
%endif
BuildRequires:  perl(Config)
BuildRequires:  perl(ExtUtils::CBuilder)
BuildRequires:  perl(Module::Build)
BuildRequires:  sed
# Runtime
BuildRequires:  perl(overload)
BuildRequires:  perl(strict)
BuildRequires:  perl(warnings)
BuildRequires:  perl(XSLoader)
# Tests only
BuildRequires:  perl(base)
BuildRequires:  perl(Sys::Hostname)
BuildRequires:  perl(Test::More)
BuildRequires:  perl(Time::HiRes)
BuildRequires:  perl(XML::XPath)
BuildRequires:  perl(XML::XPath::XMLParser)
# Optional tests
%if ! 0%{?rhel}
BuildRequires:  perl(Test::CPAN::Changes)
BuildRequires:  perl(Test::Pod) >= 1.00
BuildRequires:  perl(Test::Pod::Coverage) >= 1.00
%endif

%description
The Sys::Virt module provides a Perl XS binding to the libvirt virtual
machine management APIs. This allows machines running within arbitrary
virtualization containers to be managed with a consistent API.

%package tests
Summary:        Tests for %{name}
Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       perl-Test-Harness

%description tests
Tests from %{name}-%{version}. Execute them
with "%{_libexecdir}/%{name}/test".

%prep
%autosetup -S git -n Sys-Virt-v%{version}

# Help file to recognise the Perl scripts and normalize shebangs
for F in t/*.t; do
    perl -i -MConfig -ple 'print $Config{startperl} if $. == 1 && !s{\A#!.*perl\b}{$Config{startperl}}' "$F"
    chmod +x "$F"
done

%build
perl Build.PL installdirs=vendor
./Build

%install
./Build install destdir=%{buildroot} create_packlist=0
find %{buildroot} -type f -name '*.bs' -size 0 -delete
%{_fixperms} %{buildroot}/*

# Install tests
mkdir -p %{buildroot}/%{_libexecdir}/%{name}
cp -a t %{buildroot}/%{_libexecdir}/%{name}
rm -f %{buildroot}/%{_libexecdir}/%{name}/t/*-pod*.t
rm -f %{buildroot}/%{_libexecdir}/%{name}/t/015-changes.t
cat > %{buildroot}/%{_libexecdir}/%{name}/test << 'EOF'
#!/bin/sh
cd %{_libexecdir}/%{name} && exec prove -I . -j "$(getconf _NPROCESSORS_ONLN)"
EOF
chmod +x %{buildroot}/%{_libexecdir}/%{name}/test

%check
export HARNESS_OPTIONS=j$(perl -e 'if ($ARGV[0] =~ /.*-j([0-9][0-9]*).*/) {print $1} else {print 1}' -- '%{?_smp_mflags}')
./Build test

%files
%license LICENSE LICENSE.Artistic LICENSE.GPL
%doc AUTHORS Changes README examples/
%{perl_vendorarch}/auto/Sys*
%{perl_vendorarch}/Sys*
%{_mandir}/man3/Sys::Virt*

%files tests
%{_libexecdir}/%{name}

%changelog
* Thu Dec 17 2026 Jitka Plesnikova <jplesnik@redhat.com> - 12.10.0-1
- 12.10.0 bump (rhbz#2592647)

* Wed Nov 18 2026 Jitka Plesnikova <jplesnik@redhat.com> - 12.9.0-1
- 12.9.0 bump (rhbz#2571663)

* Fri Sep 04 2026 Jitka Plesnikova <jplesnik@redhat.com> - 12.7.0-1
- 12.7.0 bump (rhbz#2528177)

* Fri Aug 07 2026 Jitka Plesnikova <jplesnik@redhat.com> - 12.6.0-1
- 12.6.0 bump (rhbz#2512042)

* Wed Jul 22 2026 Jitka Plesnikova <jplesnik@redhat.com> - 12.5.0-3
- Perl 5.44 rebuild

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 12.5.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Mon Jul 06 2026 Jitka Plesnikova <jplesnik@redhat.com> - 12.5.0-1
- 12.5.0 bump (rhbz#2496830)

* Mon Jun 08 2026 Jitka Plesnikova <jplesnik@redhat.com> - 12.4.0-1
- 12.4.0 bump (rhbz#2485515)

* Tue May 12 2026 Jitka Plesnikova <jplesnik@redhat.com> - 12.3.0-1
- 12.3.0 bump (rhbz#2467269)

* Thu Apr 23 2026 Jitka Plesnikova <jplesnik@redhat.com> - 12.2.0-1
- 12.2.0 bump (rhbz#2453879)

* Wed Mar 11 2026 Jitka Plesnikova <jplesnik@redhat.com> - 12.1.0-1
- 12.1.0 bump (rhbz#2444105)

* Mon Jan 19 2026 Jitka Plesnikova <jplesnik@redhat.com> - 12.0.0-1
- 12.0.0 bump (rhbz#2430548)

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 11.10.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Thu Dec 11 2025 Jitka Plesnikova <jplesnik@redhat.com> - 11.10.0-1
- 11.10.0 bump (rhbz#2419316)

* Mon Nov 10 2025 Jitka Plesnikova <jplesnik@redhat.com> - 11.8.0-1
- 11.8.0 bump (rhbz#2413505)

* Tue Aug 05 2025 Jitka Plesnikova <jplesnik@redhat.com> - 11.6.0-1
- 11.6.0 bump (rhbz#2386314)

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 11.2.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Mon Jul 07 2025 Jitka Plesnikova <jplesnik@redhat.com> - 11.2.0-2
- Perl 5.42 rebuild

* Tue Jun 10 2025 Jitka Plesnikova <jplesnik@redhat.com> - 11.2.0-1
- 11.2.0 bump (rhbz#2371164)

* Thu Mar 20 2025 Jitka Plesnikova <jplesnik@redhat.com> - 11.1.0-1
- 11.1.0 bump (rhbz#2353336)

* Mon Feb 10 2025 Jitka Plesnikova <jplesnik@redhat.com> - 11.0.0-1
- 11.0.0 bump (rhbz#2344348)

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 10.9.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Tue Nov 05 2024 Jitka Plesnikova <jplesnik@redhat.com> - 10.9.0-1
- 10.9.0 bump (rhbz#2323222)

* Mon Aug 12 2024 Jitka Plesnikova <jplesnik@redhat.com> - 10.6.0-1
- 10.6.0 bump (rhbz#2303226)

* Mon Jul 22 2024 Jitka Plesnikova <jplesnik@redhat.com> - 10.5.0-1
- 10.5.0 bump (rhbz#2298295)

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 10.2.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Tue Jun 11 2024 Jitka Plesnikova <jplesnik@redhat.com> - 10.2.0-2
- Perl 5.40 rebuild

* Wed Apr 10 2024 Jitka Plesnikova <jplesnik@redhat.com> - 10.2.0-1
- 10.2.0 bump (rhbz#2274032)

* Mon Mar 04 2024 Jitka Plesnikova <jplesnik@redhat.com> - 10.1.0-1
- 10.1.0 bump (rhbz#2267343)

* Thu Jan 25 2024 Fedora Release Engineering <releng@fedoraproject.org> - 10.0.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 10.0.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Thu Jan 18 2024 Jitka Plesnikova <jplesnik@redhat.com> - 10.0.0-1
- 10.0.0 bump (rhbz#2258808)

* Wed Nov 15 2023 Jitka Plesnikova <jplesnik@redhat.com> - 9.8.0-1
- 9.8.0 bump (rhbz#2249795)

* Fri Sep 08 2023 Jitka Plesnikova <jplesnik@redhat.com> - 9.7.0-1
- 9.7.0 bump (rhbz#2237914)

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 9.4.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Tue Jul 11 2023 Jitka Plesnikova <jplesnik@redhat.com> - 9.4.0-2
- Perl 5.38 rebuild

* Mon Jul 10 2023 Jitka Plesnikova <jplesnik@redhat.com> - 9.4.0-1
- 9.4.0 bump

* Tue Apr 18 2023 Jitka Plesnikova <jplesnik@redhat.com> - 9.2.0-1
- 9.2.0 bump

* Mon Jan 30 2023 Jitka Plesnikova <jplesnik@redhat.com> - 9.0.0-1
- 9.0.0 bump

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 8.10.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Fri Dec 16 2022 Jitka Plesnikova <jplesnik@redhat.com> - 8.10.0-1
- 8.10.0 bump

* Thu Nov 03 2022 Jitka Plesnikova <jplesnik@redhat.com> - 8.9.0-1
- 8.9.0 bump

* Wed Oct 05 2022 Jitka Plesnikova <jplesnik@redhat.com> - 8.8.0-1
- 8.8.0 bump

* Mon Jul 25 2022 Jitka Plesnikova <jplesnik@redhat.com> - 8.5.0-1
- 8.5.0 bump

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 8.4.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Mon Jun 13 2022 Jitka Plesnikova <jplesnik@redhat.com> - 8.4.0-1
- 8.4.0 bump

* Wed Jun 01 2022 Jitka Plesnikova <jplesnik@redhat.com> - 8.3.0-2
- Perl 5.36 rebuild

* Wed May 04 2022 Jitka Plesnikova <jplesnik@redhat.com> - 8.2.0-1
- 8.3.0 bump

* Wed Mar 02 2022 Jitka Plesnikova <jplesnik@redhat.com> - 8.1.0-1
- 8.1.0 bump

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 8.0.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Mon Jan 17 2022 Jitka Plesnikova <jplesnik@redhat.com> - 8.0.0-1
- 8.0.0 bump

* Thu Dec 02 2021 Jitka Plesnikova <jplesnik@redhat.com> - 7.10.0-1
- 7.10.0 bump

* Tue Nov 02 2021 Jitka Plesnikova <jplesnik@redhat.com> - 7.9.0-1
- 7.9.0 bump

* Sun Oct 03 2021 Jitka Plesnikova <jplesnik@redhat.com> - 7.8.0-1
- 7.8.0 bump

* Fri Sep 03 2021 Jitka Plesnikova <jplesnik@redhat.com> - 7.7.0-1
- 7.7.0 bump

* Thu Jul 22 2021 Fedora Release Engineering <releng@fedoraproject.org> - 7.5.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Fri Jul 02 2021 Jitka Plesnikova <jplesnik@redhat.com> - 7.5.0-1
- 7.5.0 bump

* Fri Jun 04 2021 Jitka Plesnikova <jplesnik@redhat.com> - 7.4.0-1
- 7.4.0 bump

* Sun May 23 2021 Jitka Plesnikova <jplesnik@redhat.com> - 7.3.0-2
- Perl 5.34 rebuild

* Tue May 04 2021 Jitka Plesnikova <jplesnik@redhat.com> - 7.3.0-1
- 7.3.0 bump

* Tue Apr 06 2021 Jitka Plesnikova <jplesnik@redhat.com> - 7.2.0-1
- 7.2.0 bump

* Tue Mar 02 2021 Jitka Plesnikova <jplesnik@redhat.com> - 7.1.0-1
- 7.1.0 bump
- Package tests

* Wed Jan 27 2021 Fedora Release Engineering <releng@fedoraproject.org> - 7.0.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Fri Jan 15 2021 Petr Pisar <ppisar@redhat.com> - 7.0.0-1
- 7.0.0 bump
