# Perform optinal tests
%bcond_without perl_Sereal_Decoder_enables_optional_test

Name:           perl-Sereal-Decoder
Version:        7.009
Release:        1%{?dist}
Summary:        Perl deserialization for Sereal format
# lib/Sereal/Decoder.pm:    GPL+ or Artistic
## Unbundled:
# miniz.c:                  MIT and Unlicense
# snappy:                   BSD
# zstd/decompress/zstd_decompress.c:    GPLv2 or BSD
License:        GPL-1.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/release/Sereal-Decoder
Source0:        https://cpan.metacpan.org/authors/id/Y/YV/YVES/Sereal-Decoder-%{version}.tar.gz
Patch0:         Sereal-Decoder-5.004-external-miniz.patch
# Build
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
BuildRequires:  perl(B::Concise)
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
BuildRequires:  perl(integer)
BuildRequires:  perl(IPC::Open3)
BuildRequires:  perl(lib)
BuildRequires:  perl(locale)
BuildRequires:  perl(overload)
BuildRequires:  perl(re)
BuildRequires:  perl(Scalar::Util)
BuildRequires:  perl(Storable)
BuildRequires:  perl(Symbol)
BuildRequires:  perl(Test::LongString)
BuildRequires:  perl(Test::More) >= 0.88
BuildRequires:  perl(Test::Warn)
BuildRequires:  perl(Thread::Semaphore)
BuildRequires:  perl(threads)
BuildRequires:  perl(utf8)
%if %{with perl_Sereal_Decoder_enables_optional_test}
# Optional tests:
BuildRequires:  perl(Compress::Zlib)
BuildRequires:  perl(Test::MemoryGrowth)
%if !%{defined perl_bootstrap}
# Some tests require Sereal::Encoder 3.005003, but most of them do not require
# exact version. Thus do not constrain the version here.
BuildRequires:  perl(Sereal::Encoder)
BuildRequires:  perl(Tie::Array)
BuildRequires:  perl(Tie::Hash)
BuildRequires:  perl(Tie::Scalar)
%endif
%endif

%description
This library implements a deserializer for an efficient, compact-output,
and feature-rich binary protocol called Sereal.

%prep
%setup -q -n Sereal-Decoder-%{version}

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
%{_mandir}/man3/Sereal::Decoder.3*
%{_mandir}/man3/Sereal::Performance.3*

%changelog
* Sun Nov 29 2026 Paul Howarth <paul@city-fan.org> - 7.009-1
- Update to 7.009 (rhbz#2585718)
  - Make the Zstd re-entrancy test independent of hash order and temporary
    reference counts, and distinguish compression levels
  - Fix false regression-test failures on older Perls and builds with
    extended-precision NVs (GH#352, GH#353)
  - Fix bundled Zstd builds on Windows without a Unix rm command
  - Expand portability CI; require regeneration, CPAN Testers review and
    successful CI for the release commit before publication

* Fri Nov 27 2026 Paul Howarth <paul@city-fan.org> - 7.008-1
- Update to 7.008 (rhbz#2585584)
  - Speed up small-varint decoding and arrays of untracked scalar values;
    reduce temporary allocations and stack usage while preserving recursion
    limits, aliasing and readonly options
  - Reuse Zstd decompression contexts on reusable decoders instead of
    allocating a context for each packet
  - Preserve readonly and integer aliasing options when THAW callbacks reuse
    the decoder
  - Avoid calling is_utf8_string() with zero-length inputs when validating
    empty UTF-8 strings and hash keys
  - Keep Zstd regression coverage active with older or absent Encoders by using
    stored packets for Decoder tests

* Fri Nov 27 2026 Paul Howarth <paul@city-fan.org> - 7.007-1
- Update to 7.007 (rhbz#2585216)
  - Fix option lookup in cloned Perl threads, including children that outlive
    their parent thread; give each interpreter its own option lookup data;
    preserve builds with older Perl XS parsers
  - Fix bundled Zstd build races under parallel make that can cause malformed
    archives and linker failures; build the archive once before linking while
    preserving incremental rebuilds
  - Exclude the archive itself and unrelated object files from its inputs;
    replace existing archives to remove stale members

* Wed Nov 25 2026 Paul Howarth <paul@city-fan.org> - 7.005-1
- Update to 7.005 (rhbz#2584330)
  - Fix a false native long-double test failure on Intel macOS with older
    Perls; use Config's myuname value to identify the CPU and recognize
    compatible native packets
  - Decoding behavior is unchanged

* Tue Nov 24 2026 Paul Howarth <paul@city-fan.org> - 7.004-1
- Update to 7.004 (rhbz#2583632)
  - Update bundled zstd to 1.6.0, including upstream security fixes
  - Update bundled miniz to 3.1.2, including guards against inflate infinite
    loops on invalid Huffman codes
  - Add invalid-Huffman regression tests that check packet rejection and
    decoder reuse; accept decompression errors from older external miniz
    libraries without requiring a particular error code
  - Correct the documented default key order for validate_sereal_checksum() and
    the interaction between no_bless_objects and no_thaw_objects
  - Clarify checksum helper arguments, defaults and return values
  - Document the helpers as exportable functions after the methods
  - Explain when changes to defaults affect functions and objects

* Sun Nov 15 2026 Paul Howarth <paul@city-fan.org> - 7.003-1
- Update to 7.003 (rhbz#2573648)
  - Correct a false native long-double declaration test failure on older x86
    macOS Perls

* Wed Nov 11 2026 Paul Howarth <paul@city-fan.org> - 7.002-1
- Update to 7.002 (rhbz#2571890)
  - Add an opt-in paranoid preset for authenticated input, bounded
    decompression and container sizes, UTF-8 validation, restricted object
    blessing and THAW, and a recursion limit of 2048; explicit constructor
    options can override each default
  - Add allow_classes for ordinary and frozen objects and track_classes for
    per-class object counts; permit genuine Regexp objects through
    refuse_objects unless an allowlist excludes them
  - Add allow_unsigned as an explicit checksum-policy opt-out; lower the normal
    recursion limit from 10000 to 8192, or 4096 on Cygwin
  - Clarify the trust assumptions and limits of paranoid mode
  - Balance custom-op argument and result references on Perl builds with
    PERL_RC_STACK
  - Fix native floating-point declaration tests on older FreeBSD and macOS Perls
  - Remove hobodecoder's od dependency and make child tests portable on Windows
  - Bound randomized test runtime and TAP memory use, and adapt deep-recursion
    tests to Cygwin's stack

* Thu Nov  5 2026 Paul Howarth <paul@city-fan.org> - 7.001-1
- Update to 7.001 (rhbz#2564204)
  - Read protocol versions 1 through 7; decode portable little-endian v7
    floats, including IEEE binary128 on Perl builds without quadmath,
    converting values to the local NV type
  - Validate v7 native long-double declarations and reject known format,
    byte-order and size mismatches; add allow_unknown_long_double for
    explicitly trusted same-build reads of unidentified layouts; storage sizes
    must still match
  - Preserve native floating-point behavior for protocol v1-v6 input; add
    legacy_float_byteorder for older data with a known source byte order
  - Include protocol v6 v-string and negative-integer support, keyed SipHash
    verification, checksum keys, modes, policies and defaults; add
    prepare_checksum_key(), get_sereal_checksum() and validate_sereal_checksum()
  - Restore regexp character-set modifiers, /n and /xx, and report the required
    Perl version for unsupported modifiers
  - Harden malformed-input and object handling; retain Decoder handles across
    callbacks, and run output DESTROY callbacks before capturing input on Perl
    5.24
  - Restore older-Perl builds, avoid read-only regexp buffer corruption on Perl
    5.14, and correct 32-bit size handling and allocation diagnostics
  - Fix bundled Snappy builds on Haiku and hobodecoder compatibility with
    BusyBox od; improve optional-dependency diagnostics
  - Extend independent wire-format and stored corpus coverage, including real
    Fedora s390x producer captures; add a floating-point corpus collector and
    named declarations in diagnostics and hobodecoder (GH#337)
  - Ship the shared SECURITY policy and clarify security, checksum and
    floating-point interoperability documentation

* Sun Nov  1 2026 Paul Howarth <paul@city-fan.org> - 6.003-1
- Update to 6.003 (rhbz#2564204)
  - Fix bundled Snappy builds on Haiku, which has no byteswap.h
  - Use portable od arguments in hobodecoder for BusyBox systems and report
    signal termination correctly in checksum tests

* Sat Oct 31 2026 Paul Howarth <paul@city-fan.org> - 6.002-1
- Update to 6.002 (rhbz#2564204)
  - Read protocol v6 VSTRING extension tags, NEG_VARINT, and keyed SipHash
    checksums while retaining support for older packets
  - Add checksum_key, checksum_key_v1/v2/v3, checksum_mode, and checksum_policy
    options, shared and Decoder-specific defaults, prepare_checksum_key(),
    get_sereal_checksum(), and validate_sereal_checksum()
  - Restore regexp matching modifiers, including /n and /xx, and report the
    required Perl version for unsupported modifiers
  - Ship a SECURITY policy in release archives and improve the protocol
    specification, build and mixed-version compatibility tests, and general
    robustness
  - Reported fixes: regexp modifiers
    (https://github.com/Sereal/Sereal/issues/180 and
    https://github.com/Sereal/Sereal/issues/262)
  - Related work: specification (https://github.com/Sereal/Sereal/issues/218)
    and packaged security policy (https://github.com/Sereal/Sereal/issues/305)
  - Keep the Decoder alive when a callback clears its handle variable,
    preventing use-after-free during decoding and clean-up
  - Restore builds on older supported Perls without SSize_t_MAX
  - Run output DESTROY callbacks before capturing the input buffer on
    Perl 5.24, matching other supported Perls
  - Avoid corrupting regexp buffers during read-only clean-up on Perl 5.14
  - Inspect undef aliases without creating writable slots on older Perls
  - Account for Perl 5.14/5.16's regexp-copy lifetime limitation in tests
  - Fix huge-size test expectations for 32-bit Perls with 64-bit integers and
    format allocation diagnostics with the correct argument types
  - Skip only hobodecoder decompression checks when its optional Compress::Zlib
    dependency is unavailable, and show child errors
  - Report the actual missing dependency when skipping t/400_evil.t

* Wed Oct 21 2026 Paul Howarth <paul@city-fan.org> - 5.011-1
- Update to 5.011 (rhbz#2558321)
  - Robustness fixes
  - Preserve zstd deprecation warnings when building with IBM XL C on AIX
  - Raise the minimum supported Perl version to 5.14

* Wed Aug  5 2026 Paul Howarth <paul@city-fan.org> - 5.010-1
- Update to 5.010 (rhbz#2511545)
  - Reset the pending frozen-object state (thaw_av and ref_thawhash) at the
    start of every decode (Sereal GH#316)

* Thu Jul 23 2026 Jitka Plesnikova <jplesnik@redhat.com> - 5.009-3
- Perl 5.44 re-rebuild of bootstrapped packages

* Wed Jul 22 2026 Jitka Plesnikova <jplesnik@redhat.com> - 5.009-2
- Perl 5.44 rebuild

* Fri Jul 17 2026 Paul Howarth <paul@city-fan.org> - 5.009-1
- Update to 5.009 (rhbz#2501693)
  - Only use Perl's $Config{ccflags} when building bundled zstd on AIX/IBM
    toolchains, or when SEREAL_ZSTD_USE_CONFIG_CCFLAGS is set; other platforms
    now use the normal zstd build flags again

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 5.008-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jul 10 2026 Paul Howarth <paul@city-fan.org> - 5.008-1
- Update to 5.008 (rhbz#2498977)
  - Decoder now supports 'thaw_allow_classes' and 'thaw_deny_action' to control
    thaw callbacks during decoding

* Thu Jul  9 2026 Paul Howarth <paul@city-fan.org> - 5.007-1
- Update to 5.007 (rhbz#2498240)
  - Use $Config{ccflags} to compile zstd with, which should fix AIX

* Thu May 21 2026 Paul Howarth <paul@city-fan.org> - 5.006-1
- Update to 5.006 (rhbz#2480334)
  - Update bundled miniz to 3.1.1
  - Avoid deprecated ZSTD api
  - Tidy and regen

* Wed May 20 2026 Paul Howarth <paul@city-fan.org> - 5.005-1
- Update to 5.005 (rhbz#2480052)
  - Update bundled Zstd to 1.5.7, and other changes
  - Update spec to document changes from version 5
  - Security fixes - make sure that COPY tags cannot be used to read past end
    of buffer

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-17
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Mon Sep 22 2025 Paul Howarth <paul@city-fan.org> - 5.004-16
- Fix detection of miniz 3.1.0

* Sun Aug 03 2025 Dominik Mierzejewski <dominik@greysector.net> - 5.004-15
- Rebuild after bootstrapping

* Sat Aug 02 2025 Dominik Mierzejewski <dominik@greysector.net> - 5.004-14
- Rebuild and bootstrap for miniz SONAME bump (and fix include path)

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Tue Jul 08 2025 Jitka Plesnikova <jplesnik@redhat.com> - 5.004-12
- Perl 5.42 re-rebuild of bootstrapped packages

* Mon Jul 07 2025 Jitka Plesnikova <jplesnik@redhat.com> - 5.004-11
- Perl 5.42 rebuild

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Wed Jun 12 2024 Jitka Plesnikova <jplesnik@redhat.com> - 5.004-8
- Perl 5.40 re-rebuild of bootstrapped packages

* Mon Jun 10 2024 Jitka Plesnikova <jplesnik@redhat.com> - 5.004-7
- Perl 5.40 rebuild

* Thu Jan 25 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 5.004-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Wed Jul 12 2023 Jitka Plesnikova <jplesnik@redhat.com> - 5.004-3
- Perl 5.38 re-rebuild of bootstrapped packages

* Tue Jul 11 2023 Jitka Plesnikova <jplesnik@redhat.com> - 5.004-2
- Perl 5.38 rebuild

* Wed Apr 19 2023 Paul Howarth <paul@city-fan.org> - 5.004-1
- Update to 5.004 (rhbz#2188045)
  - Fix thaw ordering for frozen objects: nested THAW operations now happen in
    the documented LIFO order (GH#283, GH#285)

* Wed Feb  8 2023 Paul Howarth <paul@city-fan.org> - 5.003-1
- Update to 5.003 (rhbz#2168015)
  - Update Miniz to 3.0.2, Zstd to 1.5.2 and Devel::CheckLib to 1.16
    (note: in this package we use the system versions of these)
  - Assorted build fixes related to these updates
  - OpenBSD build fixes

* Wed Feb  1 2023 Paul Howarth <paul@city-fan.org> - 5.002-1
- Update to 5.002 (rhbz#2166280)
  - Test compatibility fixes with version 3 and earlier
  - Test compatibility fixes when no perl is already installed
  - Add t/195_backcompat.t to check if the latest decoder will seamlessly
    handle reading output from older versions
  - Ensure that Encoder depends on the correct version of the Decoder
  - Fix up Decoder tests to run on perl 5.8, which has no defined-or

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 5.001-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Tue Nov 01 2022 Petr Pisar <ppisar@redhat.com> - 5.001-3
- Finish bootstrapping against miniz-3.0.0 (bug #2137798)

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

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 4.023-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Fri Jun 03 2022 Jitka Plesnikova <jplesnik@redhat.com> - 4.023-3
- Perl 5.36 re-rebuild of bootstrapped packages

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

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 4.018-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Thu Jul 22 2021 Fedora Release Engineering <releng@fedoraproject.org> - 4.018-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Mon May 24 2021 Jitka Plesnikova <jplesnik@redhat.com> - 4.018-4
- Perl 5.34 re-rebuild of bootstrapped packages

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

* Fri Jun 26 2020 Jitka Plesnikova <jplesnik@redhat.com> - 4.014-3
- Perl 5.32 re-rebuild of bootstrapped packages

* Tue Jun 23 2020 Jitka Plesnikova <jplesnik@redhat.com> - 4.014-2
- Perl 5.32 rebuild

* Mon Jun 15 2020 Petr Pisar <ppisar@redhat.com> - 4.014-1
- 4.014 bump

* Thu Jun 11 2020 Petr Pisar <ppisar@redhat.com> - 4.012-1
- 4.012 bump

* Tue Feb 04 2020 Petr Pisar <ppisar@redhat.com> - 4.011-1
- 4.011 bump

* Mon Feb 03 2020 Petr Pisar <ppisar@redhat.com> - 4.009-1
- 4.009 bump

* Thu Jan 30 2020 Petr Pisar <ppisar@redhat.com> - 4.008-1
- 4.008 bump

* Thu Jan 30 2020 Fedora Release Engineering <releng@fedoraproject.org> - 4.007-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Fri Jul 26 2019 Fedora Release Engineering <releng@fedoraproject.org> - 4.007-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Sun Jun 02 2019 Jitka Plesnikova <jplesnik@redhat.com> - 4.007-5
- Perl 5.30 re-rebuild of bootstrapped packages

* Fri May 31 2019 Jitka Plesnikova <jplesnik@redhat.com> - 4.007-4
- Perl 5.30 rebuild

* Wed May 22 2019 Petr Pisar <ppisar@redhat.com> - 4.007-3
- Finish a bootstrap cycle when rebuild against miniz-2.1.0

* Wed May 22 2019 Petr Pisar <ppisar@redhat.com> - 4.007-2
- Rebuild against miniz-2.1.0

* Wed Apr 10 2019 Petr Pisar <ppisar@redhat.com> - 4.007-1
- 4.007 bump

* Tue Apr 09 2019 Petr Pisar <ppisar@redhat.com> - 4.006-1
- 4.006 bump

* Sat Feb 02 2019 Fedora Release Engineering <releng@fedoraproject.org> - 4.005-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_30_Mass_Rebuild

* Fri Jul 13 2018 Fedora Release Engineering <releng@fedoraproject.org> - 4.005-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_29_Mass_Rebuild

* Sat Jun 30 2018 Jitka Plesnikova <jplesnik@redhat.com> - 4.005-4
- Perl 5.28 re-rebuild of bootstrapped packages

* Fri Jun 29 2018 Jitka Plesnikova <jplesnik@redhat.com> - 4.005-3
- Perl 5.28 rebuild

* Fri Feb 09 2018 Fedora Release Engineering <releng@fedoraproject.org> - 4.005-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_28_Mass_Rebuild

* Wed Jan 24 2018 Jitka Plesnikova <jplesnik@redhat.com> - 4.005-1
- 4.005 bump

* Mon Nov 13 2017 Petr Pisar <ppisar@redhat.com> - 4.004-1
- 4.004 bump

* Thu Aug 03 2017 Fedora Release Engineering <releng@fedoraproject.org> - 3.015-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Binutils_Mass_Rebuild

* Thu Jul 27 2017 Fedora Release Engineering <releng@fedoraproject.org> - 3.015-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Mass_Rebuild

* Wed Jun 07 2017 Jitka Plesnikova <jplesnik@redhat.com> - 3.015-4
- Perl 5.26 re-rebuild of bootstrapped packages

* Mon Jun 05 2017 Jitka Plesnikova <jplesnik@redhat.com> - 3.015-3
- Perl 5.26 rebuild

* Sat Feb 11 2017 Fedora Release Engineering <releng@fedoraproject.org> - 3.015-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_26_Mass_Rebuild

* Mon Sep 05 2016 Petr Pisar <ppisar@redhat.com> - 3.015-1
- 3.015 bump

* Wed May 18 2016 Jitka Plesnikova <jplesnik@redhat.com> - 3.014-4
- Perl 5.24 re-rebuild of bootstrapped packages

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

* Fri Nov 27 2015 Petr Pisar <ppisar@redhat.com> - 3.007-2
- Do not constrain Sereal::Encoder version

* Fri Nov 27 2015 Petr Pisar <ppisar@redhat.com> - 3.007-1
- 3.007 bump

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

* Wed Nov 12 2014 Petr Pisar <ppisar@redhat.com> - 3.003-1
- 3.003 bump

* Thu Nov 06 2014 Petr Pisar <ppisar@redhat.com> - 3.002-2
- Finish Sereal bootstrap

* Fri Oct 10 2014 Petr Pisar <ppisar@redhat.com> 3.002-1
- Specfile autogenerated by cpanspec 1.78.
