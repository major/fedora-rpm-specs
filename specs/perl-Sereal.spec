# Run optional test
%if ! (0%{?rhel})
%bcond_without perl_Sereal_enables_optional_test
%else
%bcond_with perl_Sereal_enables_optional_test
%endif

Name:           perl-Sereal
Version:        7.009
Release:        1%{?dist}
Summary:        Fast, compact, powerful binary (de-)serialization
# Makefile.PL defines LICENSE
License:        GPL-1.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/release/Sereal
Source0:        https://cpan.metacpan.org/authors/id/Y/YV/YVES/Sereal-%{version}.tar.gz
BuildArch:      noarch
# Build:
BuildRequires:  coreutils
BuildRequires:  make
BuildRequires:  perl-generators
BuildRequires:  perl-interpreter
BuildRequires:  perl(:VERSION) >= 5.14
BuildRequires:  perl(Config)
BuildRequires:  perl(constant)
BuildRequires:  perl(Cwd)
# Devel::CheckLib not used
BuildRequires:  perl(ExtUtils::MakeMaker) >= 6.76
BuildRequires:  perl(strict)
BuildRequires:  perl(warnings)
# Run-time:
BuildRequires:  perl(Exporter)
BuildRequires:  perl(Sereal::Decoder) >= %{version}
BuildRequires:  perl(Sereal::Encoder) >= %{version}
# Tests:
BuildRequires:  perl(B)
BuildRequires:  perl(Carp)
BuildRequires:  perl(Data::Dumper)
BuildRequires:  perl(Devel::Peek)
BuildRequires:  perl(Encode)
BuildRequires:  perl(feature)
BuildRequires:  perl(File::Path)
BuildRequires:  perl(File::Spec)
BuildRequires:  perl(File::Temp)
# Hash::Util is needed on perl >= 5.25. It's in an eval to proceed to
# num_buckets() definition with older perls.
BuildRequires:  perl(Hash::Util)
BuildRequires:  perl(integer)
BuildRequires:  perl(IPC::Open3)
BuildRequires:  perl(lib)
BuildRequires:  perl(List::Util)
BuildRequires:  perl(locale)
BuildRequires:  perl(overload)
BuildRequires:  perl(re)
BuildRequires:  perl(Scalar::Util)
BuildRequires:  perl(Sereal::Decoder::Constants)
BuildRequires:  perl(Sereal::Encoder::Constants)
BuildRequires:  perl(Storable)
BuildRequires:  perl(Symbol)
BuildRequires:  perl(Test::LongString)
BuildRequires:  perl(Test::More) >= 0.88
BuildRequires:  perl(Test::Warn)
BuildRequires:  perl(Thread::Semaphore)
BuildRequires:  perl(threads)
BuildRequires:  perl(threads::shared)
BuildRequires:  perl(Tie::Array)
BuildRequires:  perl(Tie::Hash)
BuildRequires:  perl(Tie::Scalar)
BuildRequires:  perl(utf8)
BuildRequires:  perl(version)
%if %{with perl_Sereal_enables_optional_test}
# Optional tests:
BuildRequires:  perl(Compress::Zlib)
BuildRequires:  perl(Test::Deep) >= 0.110
BuildRequires:  perl(Test::Deep::NoTest)
BuildRequires:  perl(Test::MemoryGrowth)
%endif

%description
Sereal is an efficient, compact-output, binary and feature-rich serialization
protocol. The Perl encoder is implemented as the Sereal::Encoder module, the
Perl decoder correspondingly as Sereal::Decoder. This Sereal module is a very
thin wrapper around both Sereal::Encoder and Sereal::Decoder. It depends on
both and loads both.

%prep
%setup -q -n Sereal-%{version}

%build
perl Makefile.PL INSTALLDIRS=vendor NO_PACKLIST=1 NO_PERLLOCAL=1
%{make_build}

%install
%{make_install}
%{_fixperms} -c %{buildroot}

%check
make test

%files
%doc Changes README SECURITY
%{perl_vendorlib}/Sereal.pm
%{_mandir}/man3/Sereal.3*

%changelog
* Sun Nov 29 2026 Paul Howarth <paul@city-fan.org> - 7.009-1
- Update to 7.009 (rhbz#2585716)
  - Fix Encoder builds on threaded Perl 5.14 and 5.16
  - Fix Decoder test portability on older and extended-precision Perls; fix
    bundled Zstd builds on Windows without Unix rm
  - Broaden portability CI and require regeneration, CPAN Testers review and
    successful CI for the release commit before publication

* Fri Nov 27 2026 Paul Howarth <paul@city-fan.org> - 7.008-1
- Update to 7.008 (rhbz#2585583)
  - Improve Encoder and Decoder performance with faster scalar and varint
    handling, more efficient string deduplication, and reuse of Zstd contexts;
    reduce Encoder buffer allocation and retention
  - Preserve compression, readonly and integer aliasing settings when
    FREEZE/THAW callbacks reuse their encoder or decoder
  - Fix empty UTF-8 validation and builds with assertions enabled; existing
    wire formats and protocol compatibility are preserved

* Fri Nov 27 2026 Paul Howarth <paul@city-fan.org> - 7.007-1
- Update to 7.007 (rhbz#2585217)
  - Fix Encoder and Decoder option lookup in cloned Perl threads, including
    children that outlive their parent thread; preserve builds with older Perl
    XS parsers
  - Correct Encoder output buffer capacity reporting for Snappy, Zlib and Zstd
    compression
  - Fix bundled Zstd build races in Encoder and Decoder under parallel make,
    including malformed archives and linker failures; preserve incremental
    rebuilds and exclude stale or unrelated archive members

* Wed Nov 25 2026 Paul Howarth <paul@city-fan.org> - 7.005-1
- Update to 7.005 (rhbz#2584332)
  - Fix a false native long-double test failure on Intel macOS with older
    Perls
  - Encoding and decoding behavior are unchanged

* Tue Nov 24 2026 Paul Howarth <paul@city-fan.org> - 7.004-1
- Update to 7.004 (rhbz#2583633)
  - Update bundled zstd to 1.6.0, including upstream security fixes
  - Update bundled miniz to 3.1.2, including malformed-input fixes
  - Clarify checksum defaults and helper functions in all three manuals
  - Correct the Decoder documentation for default key selection and the
    interaction between no_bless_objects and no_thaw_objects

* Sun Nov 15 2026 Paul Howarth <paul@city-fan.org> - 7.003-1
- Update to 7.003 (rhbz#2573646)
  - Restore Encoder compilation on Perl builds without a U64 typedef and
    correct a false native long-double declaration test failure on older x86
    macOS Perls

* Wed Nov 11 2026 Paul Howarth <paul@city-fan.org> - 7.002-1
- Update to 7.002 (rhbz#2571889)
  - Add opt-in paranoid presets for Decoder and Encoder with stricter checksum,
    object and resource defaults; explicit options retain control; lower the
    normal recursion limit to 8192, or 4096 on Cygwin, and use 2048 under
    paranoid mode
  - Add allow_classes and track_classes to both modules, plus refuse_objects to
    Encoder; clarify security and module policies
  - Support refcounted Perl stacks in Decoder and Encoder custom ops, and XPerl
    hash storage in Encoder
  - Fix native floating-point declaration tests on older FreeBSD and macOS
    Perls, and adapt deep-recursion tests to Cygwin's stack
  - Load local builds during release tests and use the canonical maint/vN
    branches in the Encoder compatibility matrix
  - Add Windows and macOS Perl CI and remove hobodecoder's od dependency
  - Bound the Decoder randomized stress test for limited-memory hosts

* Fri Nov  6 2026 Paul Howarth <paul@city-fan.org> - 7.001-1
- Update to 7.001 (rhbz#2564206)
  - Roll up the v6 features and portability fixes with protocol v7; upgrade
    Decoder to version 7 throughout the fleet before emitting v7 packets
  - Use portable little-endian IEEE floating-point storage by default,
    including IEEE binary128 for extended values; offer explicit native
    long-double storage with reader compatibility checks and optional
    same-build trust for unidentified layouts
  - Include protocol v6 v-string and negative-integer support, keyed SipHash
    checksums, checksum keys, modes, policies, defaults and helper functions;
    preserve regexp modifiers, including /n and /xx
  - Preserve protocol v1-v6 numeric wire behavior and support a known source
    byte order when decoding legacy floats
  - Include callback lifetime, older-Perl, Perl 5.24, 32-bit, Haiku and BusyBox
    fixes; extend stored corpus coverage with Fedora s390x producer captures
    (GH#337)
  - Ship the shared SECURITY policy and improve the protocol specification and
    security, checksum and floating-point documentation

* Sun Nov  1 2026 Paul Howarth <paul@city-fan.org> - 6.003-1
- Update to 6.003 (rhbz#2564206)
  - Add protocol v6 VSTRING extension tags, NEG_VARINT, and keyed SipHash
    checksums; upgrade Decoder to version 6 everywhere before upgrading Encoder
    or emitting v6 packets
  - Add checksum keys, modes, policies, defaults, and checksum helper functions
    in Encoder and Decoder
  - Preserve regexp modifiers, including /n and /xx; upgrade Decoder before
    emitting these modifiers
  - Ship a SECURITY policy in release archives and improve the protocol
    specification, build and compatibility tests, and general robustness
  - Reported fixes: regexp modifiers
    (https://github.com/Sereal/Sereal/issues/180 and
    https://github.com/Sereal/Sereal/issues/262), and unsupported-type
    diagnostics (https://github.com/Sereal/Sereal/issues/191)
  - Related work: specification (https://github.com/Sereal/Sereal/issues/218)
    and packaged security policy (https://github.com/Sereal/Sereal/issues/305)
  - Prevent Decoder callbacks from freeing an active Decoder handle
  - Fix older-Perl build and Decoder compatibility issues and improve test
    portability and missing-dependency diagnostics
  - Preserve unsigned tied integer values when encoding on older Perls
  - Fix Encoder and Decoder builds on Haiku
  - Fix hobodecoder compatibility with BusyBox od and checksum test diagnostics
    for child processes terminated by signals

* Wed Oct 21 2026 Paul Howarth <paul@city-fan.org> - 5.011-1
- Update to 5.011 (rhbz#2558320)
  - Robustness fixes
  - Preserve zstd deprecation warnings when building with IBM XL C on AIX
  - Raise the minimum supported Perl version to 5.14
  - Fix the Sereal::Decoder prerequisite version in generated Sereal-Encoder
    package metadata (see https://github.com/Sereal/Sereal/issues/317)

* Wed Aug  5 2026 Paul Howarth <paul@city-fan.org> - 5.010-1
- Update to 5.010 (rhbz#2511543)
  - Reset the pending frozen-object state at the start of every decode

* Fri Jul 17 2026 Paul Howarth <paul@city-fan.org> - 5.009-1
- Update to 5.009 (rhbz#2501694)
  - Only use Perl's $Config{ccflags} when building bundled zstd on AIX/IBM
    toolchains, or when SEREAL_ZSTD_USE_CONFIG_CCFLAGS is set; other platforms
    now use the normal zstd build flags again

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 5.008-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jul 10 2026 Paul Howarth <paul@city-fan.org> - 5.008-1
- Update to 5.008 (rhbz#2498976)
  - Decoder now supports 'thaw_allow_classes' and 'thaw_deny_action' to control
    thaw callbacks during decoding

* Thu Jul  9 2026 Paul Howarth <paul@city-fan.org> - 5.007-1
- Update to 5.007 (rhbz#2498239)
  - Use $Config{ccflags} to compile zstd with, which should fix AIX

* Thu May 21 2026 Paul Howarth <paul@city-fan.org> - 5.006-1
- Update to 5.006 (rhbz#2480335)
  - Update bundled miniz to 3.1.1
  - Avoid deprecated ZSTD api
  - Tidy and regen

* Wed May 20 2026 Paul Howarth <paul@city-fan.org> - 5.005-1
- Update to 5.005
  - Update spec to document changes from version 5
  - Security fixes in decoder

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Thu Jan 25 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Wed Apr 19 2023 Paul Howarth <paul@city-fan.org> - 5.004-1
- Update to 5.004 (rhbz#2188044)
  - Decoder fixes: fix thaw ordering for frozen objects - nested THAW
    operations now happen in the documented LIFO order (GH#283, GH#285)

* Wed Feb  8 2023 Paul Howarth <paul@city-fan.org> - 5.003-1
- Update to 5.003 (rhbz#2168014)
  - Update Miniz to 3.0.2, Zstd to 1.5.2 and Devel::CheckLib to 1.16
    (note: this package uses the system versions of these)
  - Assorted build fixes related to these updates
  - OpenBSD build fixes

* Wed Feb  1 2023 Paul Howarth <paul@city-fan.org> - 5.002-1
- Update to 5.002 (rhbz#2166279)
  - Fix up Decoder tests to run on perl 5.8, which has no defined-or
  - Ensure that Encoder depends on the correct version of the Decoder
  - Test compatibility fixes when no perl is already installed
  - Add t/195_backcompat.t to check if the latest decoder will seamlessly
    handle reading output from older versions
  - Test compatibility fixes with version 3 and earlier

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 5.001-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Sun Sep  4 2022 Paul Howarth <paul@city-fan.org> - 5.001-1
- Update to 5.001
  - First official release of protocol 5
    - Better support for non-standard NV types
    - Support for the new Perl 5.36 bools
- Use SPDX-format license tag

* Thu Jul 28 2022 Paul Howarth <paul@city-fan.org> - 4.025-1
- Update to 4.025
  - Changes to the FREEZE/THAW mechanism
    - Remove the part that says that FREEZE cannot return a list; it can, and
      we have supported it for a very long time, although I have not checked
      how far back this support goes
    - If you use the FREEZE/THAW API's you should upgrade to this version or
      later
  - Test fixes for t/020_sort_keys.t hanging on some perls that do not come
    bundled with Hash::Util

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 4.023-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Tue May 31 2022 Jitka Plesnikova <jplesnik@redhat.com> - 4.023-2
- Perl 5.36 rebuild

* Sun Feb 20 2022 Paul Howarth <paul@city-fan.org> - 4.023-1
- Update to 4.023
  - Bump encoder and decoder dependencies to 4.023

* Sat Feb 19 2022 Paul Howarth <paul@city-fan.org> - 4.022-1
- Update to 4.022
  - Bump encoder and decoder dependencies to 4.022

* Fri Feb 18 2022 Paul Howarth <paul@city-fan.org> - 4.021-1
- Update to 4.021
  - Bump encoder and decoder dependencies to 4.021

* Thu Feb 17 2022 Paul Howarth <paul@city-fan.org> - 4.020-1
- Update to 4.020
  - Bump encoder and decoder dependencies to 4.020

* Mon Feb  7 2022 Paul Howarth <paul@city-fan.org> - 4.019-1
- Update to 4.019
  - Fix build issue with latest perl
  - Bump encoder and decoder dependencies to 4.019
- Fix permissions verbosely
- Make %%files list more explicit

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 4.018-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Thu Jul 22 2021 Fedora Release Engineering <releng@fedoraproject.org> - 4.018-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Fri May 21 2021 Jitka Plesnikova <jplesnik@redhat.com> - 4.018-3
- Perl 5.34 rebuild

* Wed Jan 27 2021 Fedora Release Engineering <releng@fedoraproject.org> - 4.018-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Tue Aug 04 2020 Petr Pisar <ppisar@redhat.com> - 4.018-1
- 4.018 bump

* Tue Jul 28 2020 Fedora Release Engineering <releng@fedoraproject.org> - 4.017-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Fri Jul 10 2020 Petr Pisar <ppisar@redhat.com> - 4.017-1
- 4.017 bump

* Wed Jul 08 2020 Petr Pisar <ppisar@redhat.com> - 4.015-1
- 4.015 bump

* Tue Jun 23 2020 Jitka Plesnikova <jplesnik@redhat.com> - 4.014-2
- Perl 5.32 rebuild

* Mon Jun 15 2020 Petr Pisar <ppisar@redhat.com> - 4.014-1
- 4.014 bump

* Thu Jun 11 2020 Petr Pisar <ppisar@redhat.com> - 4.012-1
- 4.012 bump

* Tue Feb 04 2020 Petr Pisar <ppisar@redhat.com> - 4.011-1
- 4.011 bump

* Mon Feb 03 2020 Petr Pisar <ppisar@redhat.com> - 4.009-2
- Build-require Hash::Util needed for tests

* Mon Feb 03 2020 Petr Pisar <ppisar@redhat.com> - 4.009-1
- 4.009 bump

* Thu Jan 30 2020 Petr Pisar <ppisar@redhat.com> - 4.008-1
- 4.008 bump

* Thu Jan 30 2020 Fedora Release Engineering <releng@fedoraproject.org> - 4.007-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Fri Jul 26 2019 Fedora Release Engineering <releng@fedoraproject.org> - 4.007-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Fri May 31 2019 Jitka Plesnikova <jplesnik@redhat.com> - 4.007-2
- Perl 5.30 rebuild

* Wed Apr 10 2019 Petr Pisar <ppisar@redhat.com> - 4.007-1
- 4.007 bump

* Tue Apr 09 2019 Petr Pisar <ppisar@redhat.com> - 4.006-1
- 4.006 bump

* Sat Feb 02 2019 Fedora Release Engineering <releng@fedoraproject.org> - 4.005-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_30_Mass_Rebuild

* Fri Jul 13 2018 Fedora Release Engineering <releng@fedoraproject.org> - 4.005-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_29_Mass_Rebuild

* Fri Jun 29 2018 Jitka Plesnikova <jplesnik@redhat.com> - 4.005-3
- Perl 5.28 rebuild

* Fri Feb 09 2018 Fedora Release Engineering <releng@fedoraproject.org> - 4.005-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_28_Mass_Rebuild

* Wed Jan 24 2018 Jitka Plesnikova <jplesnik@redhat.com> - 4.005-1
- 4.005 bump

* Tue Nov 14 2017 Petr Pisar <ppisar@redhat.com> - 4.004-1
- 4.004 bump

* Thu Jul 27 2017 Fedora Release Engineering <releng@fedoraproject.org> - 3.015-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Mass_Rebuild

* Mon Jun 05 2017 Jitka Plesnikova <jplesnik@redhat.com> - 3.015-3
- Perl 5.26 rebuild

* Sat Feb 11 2017 Fedora Release Engineering <releng@fedoraproject.org> - 3.015-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_26_Mass_Rebuild

* Mon Sep 05 2016 Petr Pisar <ppisar@redhat.com> - 3.015-1
- 3.015 bump

* Mon May 16 2016 Jitka Plesnikova <jplesnik@redhat.com> - 3.014-3
- Perl 5.24 rebuild

* Thu Feb 04 2016 Fedora Release Engineering <releng@fedoraproject.org> - 3.014-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_24_Mass_Rebuild

* Mon Dec 07 2015 Petr Pisar <ppisar@redhat.com> - 3.014-1
- 3.014 bump

* Wed Dec 02 2015 Petr Pisar <ppisar@redhat.com> - 3.009-1
- 3.009 bump

* Mon Nov 30 2015 Petr Pisar <ppisar@redhat.com> - 3.008-1
- 3.008 bump

* Fri Nov 27 2015 Petr Pisar <ppisar@redhat.com> - 3.007-1
- 3.007 bump

* Mon Nov 16 2015 Petr Pisar <ppisar@redhat.com> - 3.006-1
- 3.006 bump

* Tue Sep 29 2015 Petr Pisar <ppisar@redhat.com> 3.005-1
- Specfile autogenerated by cpanspec 1.78.
