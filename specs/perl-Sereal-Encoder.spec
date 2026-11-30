# Run optional tests
%if ! (0%{?rhel})
%bcond_without perl_Sereal_Encoder_enables_optional_test
%else
%bcond_with perl_Sereal_Encoder_enables_optional_test
%endif

Name:           perl-Sereal-Encoder
Version:        7.009
Release:        1%{?dist}
Summary:        Perl serialization into Sereal format
# lib/Sereal/Encoder.pm:    GPL+ or Artistic
# qsort.h:                  LGPLv2+ (borrowed from glibc)
## Unbundled
# miniz.c:                  MIT and Unlicense
# snappy:                   BSD
# zstd/decompress/zstd_decompress.c:   GPLv2 or BSD
# See <https://github.com/Sereal/Sereal/issues/72>
License:        (GPL-1.0-or-later OR Artistic-1.0-Perl) AND LGPL-2.1-or-later
URL:            https://metacpan.org/release/Sereal-Encoder
Source0:        https://cpan.metacpan.org/authors/id/Y/YV/YVES/Sereal-Encoder-%{version}.tar.gz
Patch0:         Sereal-Encoder-5.004-external-miniz.patch
# Build:
BuildRequires:  coreutils
BuildRequires:  csnappy-devel
BuildRequires:  findutils
BuildRequires:  gcc
BuildRequires:  libzstd-devel
BuildRequires:  make
BuildRequires:  miniz-devel
BuildRequires:  perl-devel
BuildRequires:  perl-generators
BuildRequires:  perl-interpreter
BuildRequires:  perl(:VERSION) >= 5.14
BuildRequires:  perl(Config)
BuildRequires:  perl(constant)
BuildRequires:  perl(Devel::CheckLib) >= 1.16
BuildRequires:  perl(ExtUtils::MakeMaker) >= 7.0
BuildRequires:  perl(strict)
BuildRequires:  perl(warnings)
# Run-time:
BuildRequires:  perl(Carp)
BuildRequires:  perl(Exporter)
BuildRequires:  perl(XSLoader)
# Tests:
BuildRequires:  perl(B)
BuildRequires:  perl(blib)
BuildRequires:  perl(Cwd)
BuildRequires:  perl(Data::Dumper)
BuildRequires:  perl(Devel::Peek)
BuildRequires:  perl(Encode)
BuildRequires:  perl(feature)
BuildRequires:  perl(File::Path)
BuildRequires:  perl(File::Spec)
BuildRequires:  perl(File::Temp)
BuildRequires:  perl(Getopt::Long)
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
BuildRequires:  perl(Sereal::Decoder) >= %{version}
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
%if %{with perl_Sereal_Encoder_enables_optional_test}
# Optional tests:
BuildRequires:  perl(Compress::Zlib)
BuildRequires:  perl(Test::Deep) >= 0.110
BuildRequires:  perl(Test::Deep::NoTest)
%endif

%description
This library implements an efficient, compact-output, and feature-rich
serializer using a binary protocol called Sereal.

%prep
%setup -q -n Sereal-Encoder-%{version}

# Fix detection of miniz 3.1.0
%patch -P0

# Remove bundled Perl modules
rm -r ./inc/Devel
perl -i -ne 'print $_ unless m{^inc/Devel/}' MANIFEST
# Remove bundled csnappy
rm -r ./snappy
perl -i -ne 'print $_ unless m{^snappy/}' MANIFEST
# Remove bundled miniz
rm miniz.*
perl -i -ne 'print $_ unless m{^miniz\.}' MANIFEST
# Remove bundled zstd
rm -r zstd
perl -i -ne 'print $_ unless m{^zstd/}' MANIFEST

%build
unset DEBUG SEREAL_USE_BUNDLED_LIBS SEREAL_USE_BUNDLED_CSNAPPY \
    SEREAL_USE_BUNDLED_MINIZ SEREAL_USE_BUNDLED_ZSTD
perl Makefile.PL INSTALLDIRS=vendor NO_PACKLIST=1 NO_PERLLOCAL=1 OPTIMIZE="%{optflags}" INC="$(pkg-config --cflags miniz)"
%{make_build}

%install
%{make_install}
find %{buildroot} -type f -name '*.bs' -empty -delete
%{_fixperms} -c %{buildroot}

%check
make test

%files
%doc Changes SECURITY
%{perl_vendorarch}/auto/Sereal/
%{perl_vendorarch}/Sereal/
%{_mandir}/man3/Sereal::Encoder.3*

%changelog
* Sun Nov 29 2026 Paul Howarth <paul@city-fan.org> - 7.009-1
- Update to 7.009 (rhbz#2585717)
  - Fix string deduplication builds on threaded Perl 5.14 and 5.16
  - Fix bundled Zstd builds on Windows without a Unix rm command
  - Expand portability CI; require regeneration, CPAN Testers review and
    successful CI for the release commit before publication

* Fri Nov 27 2026 Paul Howarth <paul@city-fan.org> - 7.008-1
- Update to 7.008 (rhbz#2585582)
  - Speed up scalar, string and small-varint encoding, and reduce stack usage
    by keeping larger helpers out of the hot path
  - Reduce allocation overhead for dedupe_strings and aliased_dedupe_strings
    with a single C string table; preserve binary/UTF-8 distinctions and
    reference tracking
  - Reuse Zstd compression contexts on reusable encoders for payloads up to
    512 KiB, avoiding repeated context allocation
  - Improve buffer growth and container preallocation; limit retained buffers
    on reusable encoders to 1 MiB after large payloads, and strengthen buffer
    size and overflow checks
  - Preserve compression levels when FREEZE callbacks reuse the encoder
  - Fix builds with assertions enabled on Perl 5.36 and later

* Fri Nov 27 2026 Paul Howarth <paul@city-fan.org> - 7.007-1
- Update to 7.007 (rhbz#2585215)
  - Fix option lookup in cloned Perl threads, including children that outlive
    their parent thread; give each interpreter its own option lookup data;
    preserve builds with older Perl XS parsers
  - Pass the actual remaining output buffer capacity to Snappy, Zlib and Zstd
    after writing packet headers and length prefixes; add round-trip coverage
    across supported compression formats and protocol versions
  - Fix bundled Zstd build races under parallel make that can cause malformed
    archives and linker failures; build the archive once before linking while
    preserving incremental rebuilds
  - Exclude the archive itself and unrelated object files from its inputs;
    replace existing archives to remove stale members

* Wed Nov 25 2026 Paul Howarth <paul@city-fan.org> - 7.005-1
- Update to 7.005 (rhbz#2584329)
  - Fix a false native long-double test failure on Intel macOS with older
    Perls; use Config's myuname value to identify the CPU in the shared test
  - Encoding behavior is unchanged

* Tue Nov 24 2026 Paul Howarth <paul@city-fan.org> - 7.004-1
- Update to 7.004 (rhbz#2583631)
  - Update bundled zstd to 1.6.0, including upstream security fixes
  - Update bundled miniz to 3.1.2
  - Clarify checksum helper arguments, defaults and return values
  - Document the helpers as exportable functions after the methods
  - Explain when changes to defaults affect functions and objects

* Sun Nov 15 2026 Paul Howarth <paul@city-fan.org> - 7.003-1
- Update to 7.003 (rhbz#2573647)
  - Restore compilation on Perl builds without a U64 typedef, including
    reported 32-bit and older-Perl configurations
  - Correct a false native long-double declaration test failure on older x86
    macOS Perls

* Wed Nov 11 2026 Paul Howarth <paul@city-fan.org> - 7.002-1
- Update to 7.002 (rhbz#2571891)
  - Add an opt-in paranoid preset that requires a checksum key, uses IEEE
    double output, refuses objects by default, rejects unknown options, and
    limits recursion to 2048; explicit constructor options can override each
    default
  - Add allow_classes, refuse_objects and track_classes for object policy and
    per-class counts; permit genuine Regexp objects through refuse_objects;
    croak_on_bless still rejects them
  - Add allow_unsigned as an explicit checksum-policy opt-out; lower the normal
    recursion limit from 10000 to 8192, or 4096 on Cygwin
  - Document the preset's precision and callback implications
  - Traverse XPerl hash storage through its entry API
  - Balance custom-op result references on Perl builds with PERL_RC_STACK
  - Fix native floating-point declaration tests on older FreeBSD and macOS
    Perls
  - Make the magical-array child test portable on Windows

* Fri Nov  6 2026 Paul Howarth <paul@city-fan.org> - 7.001-1
- Update to 7.001 (rhbz#2564205)
  - Use protocol v7 by default, with portable little-endian IEEE floating-point
    storage; extended values use IEEE binary128 by default, including on
    long-double Perl builds
  - Add float_type (std/native) for explicit native long-double output; declare
    the native format, byte order and storage size once per document, and clear
    known padding; unidentified layouts support explicitly trusted same-build
    round trips
  - Preserve protocol v1-v6 numeric output behavior and keep v7 header floats
    portable; upgrade Decoder to version 7 before emitting v7 packets
  - Include protocol v6 support for v-strings, negative-integer encoding and
    keyed SipHash checksums; add checksum keys, modes, policies, shared and
    module-specific defaults, and prepare_checksum_key()
  - Preserve regexp character-set modifiers, /n and /xx, and improve
    unsupported-type diagnostics
  - Preserve unsigned tied integer values on older Perls and strengthen
    callback lifetime handling
  - Fix bundled Snappy builds on Haiku and hobodecoder compatibility with
    BusyBox od; improve older-Perl and optional-dependency handling
  - Extend hobodecoder and stored corpus coverage for portable and native
    floats; include real Fedora s390x producer captures for regression tests
    (GH#337)
  - Ship the shared SECURITY policy and clarify security, checksum and
    floating-point interoperability documentation

* Sun Nov  1 2026 Paul Howarth <paul@city-fan.org> - 6.003-1
- Update to 6.003 (rhbz#2564205)
  - Add protocol v6 support for VSTRING extension tags, NEG_VARINT, and keyed
    SipHash checksums; upgrade Decoder to version 6 throughout the fleet before
    emitting v6 packets
  - Add checksum_key, checksum_key_v1/v2/v3, checksum_mode, and checksum_policy
    options, shared and Encoder-specific defaults, and prepare_checksum_key()
  - Preserve regexp character set modifiers, /n, and /xx; upgrade Decoder
    before emitting these modifiers
  - Ship a SECURITY policy in release archives and improve the protocol
    specification, diagnostics, build and compatibility tests, and general
    robustness
  - Reported fixes: regexp modifiers
    (https://github.com/Sereal/Sereal/issues/180 and
    https://github.com/Sereal/Sereal/issues/262), and unsupported-type
    diagnostics (https://github.com/Sereal/Sereal/issues/191)
  - Related work: specification (https://github.com/Sereal/Sereal/issues/218)
    and packaged security policy (https://github.com/Sereal/Sereal/issues/305)
  - Preserve unsigned tied integer values on older Perls instead of converting
    their private cached values through a signed integer
  - Keep sorted-key wire expectations independent of Perl's temporary hash
    reference counts
  - Report the actual missing dependency when skipping t/400_evil.t
  - Skip only hobodecoder decompression checks when its optional
    Compress::Zlib dependency is unavailable, and show child errors
  - Fix bundled Snappy builds on Haiku, which has no byteswap.h
  - Use portable od arguments in hobodecoder for BusyBox systems and report
    signal termination correctly in checksum tests

* Wed Oct 21 2026 Paul Howarth <paul@city-fan.org> - 5.011-1
- Update to 5.011 (rhbz#2558319)
  - Robustness fixes
  - Preserve zstd deprecation warnings when building with IBM XL C on AIX
  - Raise the minimum supported Perl version to 5.14
  - Fix the Sereal::Decoder prerequisite version in generated package metadata
    (see https://github.com/Sereal/Sereal/issues/317)

* Wed Aug  5 2026 Paul Howarth <paul@city-fan.org> - 5.010-1
- Update to 5.010 (rhbz#2511546)
  - Released to match Decoder version

* Wed Jul 22 2026 Jitka Plesnikova <jplesnik@redhat.com> - 5.009-2
- Perl 5.44 rebuild

* Fri Jul 17 2026 Paul Howarth <paul@city-fan.org> - 5.009-1
- Update to 5.009 (rhbz#2501695)
  - Only use Perl's $Config{ccflags} when building bundled zstd on AIX/IBM
    toolchains, or when SEREAL_ZSTD_USE_CONFIG_CCFLAGS is set; other platforms
    now use the normal zstd build flags again

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 5.008-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jul 10 2026 Paul Howarth <paul@city-fan.org> - 5.008-1
- Update to 5.008 (rhbz#2498975)
  - Released to match Decoder version

* Thu Jul  9 2026 Paul Howarth <paul@city-fan.org> - 5.007-1
- Update to 5.007 (rhbz#2498241)
  - Use $Config{ccflags} to compile zstd with, which should fix AIX

* Thu May 21 2026 Paul Howarth <paul@city-fan.org> - 5.006-1
- Update to 5.006 (rhbz#2480336)
  - Update bundled miniz to 3.1.1
  - Avoid deprecated ZSTD api
  - Tidy and regen

* Wed May 20 2026 Paul Howarth <paul@city-fan.org> - 5.005-1
- Update to 5.005
  - Update spec to document changes from version 5
  - Security fixes in decoder

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Mon Sep 22 2025 Paul Howarth <paul@city-fan.org> - 5.004-12
- Fix detection of miniz 3.1.0

* Sat Aug 02 2025 Dominik Mierzejewski <dominik@greysector.net> - 5.004-11
- Rebuilt for miniz SONAME bump (and fixed include path)

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Mon Jul 07 2025 Jitka Plesnikova <jplesnik@redhat.com> - 5.004-9
- Perl 5.42 rebuild

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Mon Jun 10 2024 Jitka Plesnikova <jplesnik@redhat.com> - 5.004-6
- Perl 5.40 rebuild

* Thu Jan 25 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Tue Jul 11 2023 Jitka Plesnikova <jplesnik@redhat.com> - 5.004-2
- Perl 5.38 rebuild

* Wed Apr 19 2023 Paul Howarth <paul@city-fan.org> - 5.004-1
- Update to 5.004 (rhbz#2188043)
  - Decoder fixes: fix thaw ordering for frozen objects - nested THAW
    operations now happen in the documented LIFO order (GH#283, GH#285)

* Wed Feb  8 2023 Paul Howarth <paul@city-fan.org> - 5.003-1
- Update to 5.003 (rhbz#2168016)
  - Update Miniz to 3.0.2, Zstd to 1.5.2 and Devel::CheckLib to 1.16
    (note: this package uses the system versions of these)
  - Assorted build fixes related to these updates
  - OpenBSD build fixes

* Wed Feb  1 2023 Paul Howarth <paul@city-fan.org> - 5.002-1
- Update to 5.002 (rhbz#2166281)
  - Fix up Decoder tests to run on perl 5.8, which has no defined-or
  - Ensure that Encoder depends on the correct version of the Decoder
  - Test compatibility fixes when no perl is already installed
  - Add t/195_backcompat.t to check if the latest decoder will seamlessly
    handle reading output from older versions
  - Test compatibility fixes with version 3 and earlier

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 5.001-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Tue Nov 01 2022 Petr Pisar <ppisar@redhat.com> - 5.001-2
- Rebuild against miniz-3.0.0 (bug #2137798)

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
    - If you use the FREEZE/THAW API's you should upgrade to this version
  - Test fixes for t/020_sort_keys.t hanging on some perls that do not come
    bundled with Hash::Util

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 4.023-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Tue May 31 2022 Jitka Plesnikova <jplesnik@redhat.com> - 4.023-2
- Perl 5.36 rebuild

* Sun Feb 20 2022 Paul Howarth <paul@city-fan.org> - 4.023-1
- Update to 4.023
  - Make it possible to upgrade with passing tests when using
    Sereal::Decoder 4.015-4.019 on threaded debugging perls

* Sat Feb 19 2022 Paul Howarth <paul@city-fan.org> - 4.022-1
- Update to 4.022
  - Better logic to make it possible to upgrade with passing tests when using
    Sereal::Decoder 4.019 on threaded debugging perls

* Fri Feb 18 2022 Paul Howarth <paul@city-fan.org> - 4.021-1
- Update to 4.021
  - Make it possible to upgrade with passing tests when using
    Sereal::Decoder 4.019 on threaded debugging perls

* Thu Feb 17 2022 Paul Howarth <paul@city-fan.org> - 4.020-1
- Update to 4.020
  - Fix "panic: free from wrong pool" errors on threaded builds

* Mon Feb  7 2022 Paul Howarth <paul@city-fan.org> - 4.019-1
- Update to 4.019
  - Fix build issue with latest perl
  - Update bundled zstd to 1.5.1 (note: this package uses system zstd)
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

* Thu Jan 30 2020 Fedora Release Engineering <releng@fedoraproject.org> - 4.007-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Fri Jul 26 2019 Fedora Release Engineering <releng@fedoraproject.org> - 4.007-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Fri May 31 2019 Jitka Plesnikova <jplesnik@redhat.com> - 4.007-4
- Perl 5.30 rebuild

* Wed May 22 2019 Petr Pisar <ppisar@redhat.com> - 4.007-3
- Rebuild against miniz-2.1.0

* Fri Apr 26 2019 Petr Pisar <ppisar@redhat.com> - 4.007-2
- Correct a summary (bug #1703269)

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

* Thu Aug 03 2017 Fedora Release Engineering <releng@fedoraproject.org> - 3.015-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Binutils_Mass_Rebuild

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
- License changed to ((GPL+ or Artistic) and LGPLv2+)

* Tue Nov 24 2015 Petr Pisar <ppisar@redhat.com> - 3.006-2
- Sereal::Decoder is always needed for tests

* Mon Nov 16 2015 Petr Pisar <ppisar@redhat.com> - 3.006-1
- 3.006 bump

* Thu Jun 18 2015 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 3.005-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_23_Mass_Rebuild

* Wed Jun 10 2015 Jitka Plesnikova <jplesnik@redhat.com> - 3.005-3
- Perl 5.22 re-rebuild of bootstrapped packages

* Sat Jun 06 2015 Jitka Plesnikova <jplesnik@redhat.com> - 3.005-2
- Perl 5.22 rebuild

* Tue Jan 06 2015 Petr Pisar <ppisar@redhat.com> - 3.005-1
- 3.005 bump

* Mon Jan 05 2015 Petr Pisar <ppisar@redhat.com> - 3.004-1
- 3.004 bump

* Thu Nov 06 2014 Petr Pisar <ppisar@redhat.com> - 3.003-2
- Finish Sereal bootstrap

* Tue Nov 04 2014 Petr Pisar <ppisar@redhat.com> - 3.003-1
- 3.003 bump

* Fri Oct 10 2014 Petr Pisar <ppisar@redhat.com> 3.002-1
- Specfile autogenerated by cpanspec 1.78.
