# Perform optional tests
# Build-cycle: perl-Class-DBI → perl-DBD-Pg → perl-DBI → perl-Clone
%bcond perl_Clone_enables_optional_test %[%{undefined rhel} && %{undefined perl_bootstrap}]

Name:           perl-Clone
Version:        0.53
Release:        1%{?dist}
Summary:        Recursively copy perl data types
License:        GPL-1.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/release/Clone
Source0:        https://cpan.metacpan.org/modules/by-module/Clone/Clone-%{version}.tar.gz
# Build
BuildRequires:  coreutils
BuildRequires:  findutils
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  perl-devel
BuildRequires:  perl-generators
BuildRequires:  perl-interpreter
BuildRequires:  perl(Config)
BuildRequires:  perl(ExtUtils::MakeMaker) >= 6.76
BuildRequires:  perl(strict)
BuildRequires:  perl(warnings)
# Run-time:
BuildRequires:  perl(Exporter)
BuildRequires:  perl(XSLoader)
# Tests:
BuildRequires:  perl(B)
BuildRequires:  perl(B::COW) >= 0.004
BuildRequires:  perl(constant)
BuildRequires:  perl(File::Spec)
BuildRequires:  perl(fields)
BuildRequires:  perl(locale)
BuildRequires:  perl(overload)
BuildRequires:  perl(Scalar::Util)
BuildRequires:  perl(Test::More) >= 0.88
BuildRequires:  perl(Text::Abbrev)
BuildRequires:  perl(threads)
BuildRequires:  perl(threads::shared)
BuildRequires:  perl(Tie::Hash)
BuildRequires:  perl(utf8)
BuildRequires:  perl(vars)
BuildRequires:  perl(version)
%if %{with perl_Clone_enables_optional_test}
# Optional tests:
BuildRequires:  perl(base)
BuildRequires:  perl(Class::DBI)
BuildRequires:  perl(Data::Dumper)
BuildRequires:  perl(DBD::SQLite)
BuildRequires:  perl(DBI)
BuildRequires:  perl(Devel::Peek)
BuildRequires:  perl(Hash::Util)
BuildRequires:  perl(Hash::Util::FieldHash)
# HTTP::XSHeaders not available in Fedora
BuildRequires:  perl(IO::File)
BuildRequires:  perl(IO::Handle)
BuildRequires:  perl(IO::Socket::INET)
BuildRequires:  perl(Math::BigInt)
BuildRequires:  perl(Math::BigInt::GMP)
BuildRequires:  perl(POSIX)
BuildRequires:  perl(PPI)
BuildRequires:  perl(Storable)
BuildRequires:  perl(Taint::Runtime)
%endif
# Dependencies
# (none)

%{?perl_default_filter}

%description
This module provides a clone() method that makes recursive
copies of nested hash, array, scalar and reference types,
including tied variables and objects.

clone() takes a scalar argument and an optional parameter that
can be used to limit the depth of the copy. To duplicate lists,
arrays or hashes, pass them in by reference.

%package tests
Summary:        Tests for %{name}
BuildArch:      noarch
Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       perl-Test-Harness
Requires:       perl(fields)
Requires:       perl(Text::Abbrev)
%if %{with perl_Clone_enables_optional_test}
Requires:       perl(base)
Requires:       perl(Class::DBI)
Requires:       perl(Data::Dumper)
Requires:       perl(DBD::SQLite)
Requires:       perl(DBI)
Requires:       perl(Devel::Peek)
Requires:       perl(Hash::Util)
Requires:       perl(Hash::Util::FieldHash)
Requires:       perl(IO::File)
Requires:       perl(IO::Handle)
Requires:       perl(IO::Socket::INET)
Requires:       perl(Math::BigInt)
Requires:       perl(Math::BigInt::GMP)
Requires:       perl(POSIX)
Requires:       perl(PPI)
Requires:       perl(Storable)
Requires:       perl(Taint::Runtime)
%endif

%description tests
Tests from %{name}. Execute them
with "%{_libexecdir}/%{name}/test".

%prep
%setup -q -n Clone-%{version}
# Help generators to recognize Perl scripts
for F in t/*.t t/*.pl; do
    perl -i -MConfig -ple 'print $Config{startperl} if $. == 1 && !s{\A#!\s*perl}{$Config{startperl}}' "$F"
    chmod +x "$F"
done

%build
perl Makefile.PL INSTALLDIRS=vendor NO_PACKLIST=1 NO_PERLLOCAL=1 OPTIMIZE="%{optflags}"
%{make_build}

%install
%{make_install}
find %{buildroot} -type f -name '*.bs' -empty -delete
%{_fixperms} -c %{buildroot}
# Install tests
mkdir -p %{buildroot}%{_libexecdir}/%{name}
cp -a t %{buildroot}%{_libexecdir}/%{name}
cat > %{buildroot}%{_libexecdir}/%{name}/test << 'EOF'
#!/bin/sh
cd %{_libexecdir}/%{name} && exec prove -I . -j "$(getconf _NPROCESSORS_ONLN)"
EOF
chmod +x %{buildroot}%{_libexecdir}/%{name}/test

%check
export HARNESS_OPTIONS=j$(perl -e 'if ($ARGV[0] =~ /.*-j([0-9][0-9]*).*/) {print $1} else {print 1}' -- '%{?_smp_mflags}')
make test

%files
%doc AI_POLICY.md Changes README.md SECURITY.md
%{perl_vendorarch}/auto/Clone/
%{perl_vendorarch}/Clone.pm
%{_mandir}/man3/Clone.3*

%files tests
%{_libexecdir}/%{name}

%changelog
* Wed Dec 16 2026 Paul Howarth <paul@city-fan.org> - 0.53-1
- Update to 0.53
  - Security: Fix CVE-2026-151077 (GHSA-q3r2-g229-9gcc): A hash, array or
    object held in a threads::shared array, or a shared element passed to
    clone() directly, is cloned instead of aliased to the shared original; past
    the recursion limit the clone no longer reads or writes a freed shared
    array; clone($x, 0) on a threads::shared element now returns a copy of the
    element's value, not the live proxy
  - Security: Fix CVE-2026-151078 (GHSA-38q2-qch7-jfhq): A tied FETCH that
    freed data already cloned let new data reuse its address and get the wrong
    clone, or one of another type, or freed a container clone was still
    walking; clone now keeps each source alive while it needs it; data freed by
    perl code during clone() (a tied FETCH) is now held until clone() returns,
    so its DESTROY runs later
  - Security: Fix CVE-2026-151079 (GHSA-c6cr-cqg4-78qc): Use-after-free when a
    tied FETCH clears, refills or lists the hash being cloned; clone no longer
    reads a freed key or entry, stores a value under a wrong key, or loops
    forever past the recursion limit; a tied hash walked directly (past the
    recursion limit, or threads::shared) now has all its NEXTKEYs run before
    its FETCHes; an entry a FETCH deletes while its hash is cloned is now kept
    in the clone; in each hash, values that are references or tied/magical are
    cloned after the plain ones, so tied FETCHes may run in a different order
  - Security: Fix CVE-2026-151080 (GHSA-rpvp-qxxm-wh63): Past the depth limit,
    a scalar held in several slots is cloned once and shared in the clone, as
    below the limit; it was copied once per slot, exhausting memory
  - Security: Fix CVE-2026-151081 (GHSA-prqp-85pp-54mh): cloning a
    threads::shared hash that refers back to itself no longer loops until out
    of memory, and a shared hash reached by several paths is cloned once
  - Security: Fix CVE-2026-151082 (GHSA-3p4v-3rw7-wxw6): A clone() that croaks
    part-way now weakens the weak references it already copied, so a partial
    copy held together by weak back-links is freed instead of leaking
  - Security: Fix a use-after-free when a tied FETCH, run while the tie of a
    variable is cloned, unties that variable; clone stops copying the freed tie
    and returns a plain copy

* Tue Dec 15 2026 Paul Howarth <paul@city-fan.org> - 0.52-3
- Add fields.pm for tests package

* Tue Dec 15 2026 Paul Howarth <paul@city-fan.org> - 0.52-2
- Add further dependencies for tests package

* Tue Dec 15 2026 Paul Howarth <paul@city-fan.org> - 0.52-1
- Update to 0.52
  - Security: Fix CVE-2026-149919 (GHSA-2xg3-wx6v-w2jp): Clone copied
    perl-internal and XS extension magic to the clone, causing memory
    corruption (use-after-free, double free, out-of-bounds reads and writes)
    and binding clones of %%ENV and %%SIG to the process; the magic fixes
    below are all part of it
  - Security: Fix CVE-2026-151076 (GHSA-36w8-2fp8-rfpw): Heap over-read from
    hash keys read through a tie; see the encoding entry below
  - Fix: Cloning a UTF-8 string no longer copies perl's internal length cache
  - Fix: A clone of %%ENV, %%SIG or a special variable such as $0 is plain data
    and no longer bound to the process
  - A clone of a scalar special variable such as $1 is now a snapshot of its
    value; tied special hashes (%%+, %%-, %%!) stay tied
  - Fix: Cloning @-, @+ or an overloaded package stash no longer copies
    perl-internal magic
  - Fix: Clone copies only the perl-internal magic it knows to be safe; any
    other magic is left off the clone
  - A clone of @ISA is a plain array
  - Fix: pos() of a cloned string now matches the original, also after a
    zero-length match
  - Fix: Clone no longer copies the internal data of XS extension objects; such
    objects (e.g. Math::BigInt::GMP) are cloned without it, so use the class's
    copy method or Storable's dclone for them (CVE-2026-149919)
  - Fix: A cloned qr// no longer depends on the original on perl 5.10 and older
  - Fix: Keys of a cloned threads::shared hash, or of a tied hash cloned past
    the recursion limit, keep their encoding; they were stored with the wrong
    encoding (regression in 0.48_07; CVE-2026-151076)
  - Fix: A croak in the middle of a clone (e.g. a tied FETCH that dies) no
    longer leaks the part of the copy already built (GH#152)
  - Doc: The second argument of clone() limits the copy depth; it does not
    raise the recursion limit, as the POD used to say (GH#160)
  - Doc: The repository and bug tracker moved to
    https://github.com/cpan-authors/Clone
  - Fix: Stop using the 5.10 defined-or operator (//) in t/16 and t/17, which
    made both files fail to compile on threaded perl 5.8 (GH#162)
  - Test: Add t/33-perl58-syntax.t, a static check guarding shipped
    .t/.pl/.pm/.PL files against 5.10+ syntax, plus a CI job to run it (the
    old-perl CI images are unthreaded, so they exit in BEGIN before parsing the
    thread tests - which is why GH#162 reached CPAN)
  - Tests: Skip t/16-threads-shared.t when threads::shared predates
    shared_clone() (1.21), fixing a hard failure on perl 5.10.0 (GH#161)
  - Tests: Skip t/17-threads-classdbi.t's thread subtests on perl 5.10.0,
    which SEGV at thread creation; suspected perl 5.10.0 ithreads bug,
    not yet reproduced, so a Clone bug is not ruled out (GH#161)

* Sun Oct  4 2026 Paul Howarth <paul@city-fan.org> - 0.51-1
- Update to 0.51
  - Fix: Clone deep hash and mixed array/hash structures past MAX_DEPTH without
    C stack growth (GH#121, GH#146)
  - Fix: Support cloning Perl 5.38+ class instances (SVt_PVOBJ)
  - Fix: Count nesting depth, not call count, in rdepth
  - Fix: Honour depth==0 when rdepth exceeds MAX_DEPTH on wide structures
  - Fix: Preserve shared RV identity in rv_clone_iterative
  - Fix: Guard rv_clone_iterative against scalar-ref cycles past MAX_DEPTH
  - Fix: Share non-cloneable leaves in rv_clone_iterative
  - Fix: Preserve blessings in iterative array chain walking (GH#121)
  - Fix: Deep-copy leaf scalars past MAX_DEPTH instead of aliasing
  - Fix: Release cloned mg_obj refcount after sv_magic (memory leak)
  - Fix: Remove leaked Newxz buffer in magic mg_ptr cloning
  - Fix: Use SAVEFREESV for exception-safe hseen/weakrefs cleanup
  - Fix: Avoid shell in ps invocation for MacPorts / sandboxed macOS (GH#122)
  - Refactor: Extract magic cloning to clone_magic() helper
  - Refactor: Fix TRACEME debug infrastructure for 64-bit and MSVC
  - Chore: Update ppport.h from 3.68 to 3.73
  - Test: Add coverage for clone($ref, $depth), edge cases, class objects
  - Docs: Fix duplicate Synopsis header and update LIMITATIONS section
  - CI: Add macOS, refresh Linux distro matrix, fix Windows build step

* Wed Jul 22 2026 Jitka Plesnikova <jplesnik@redhat.com> - 0.50-3
- Perl 5.44 rebuild

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.50-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Sat Mar 28 2026 Paul Howarth <paul@city-fan.org> - 0.50-1
- Update to 0.50
  - Fix: Deep-copy HVs past MAX_DEPTH instead of aliasing (GH#93)
  - Fix: Strip macOS xattrs from dist directory before packaging
  - Clean-up: Remove unreachable break and empty magic_ref if-body in Clone.xs
  - Docs: Update MAX_DEPTH limits to reflect actual platform values
  - Docs: Add SECURITY.md policy for vulnerability reporting
  - Prefer using gtar in Makefile.PL

* Thu Mar 26 2026 Paul Howarth <paul@city-fan.org> - 0.49-1
- Update to 0.49
  - Try to exclude macOS extended attributes from dist tarball
  - Fix: Suppress DBI STDERR noise in t/13-io-handle.t (GH#82)
  - Fix: Skip DBI fork tests on Windows
  - Fix: Remove spurious warn output in t/03-scalar.t
  - Add AI_POLICY.md documenting AI-assisted workflow

* Thu Mar 05 2026 Petr Pisar <ppisar@redhat.com> - 0.48-3
- Package the tests and run them in parallel

* Wed Mar 04 2026 Yaakov Selkowitz <yselkowi@redhat.com> - 0.48-2
- Disable optional tests in RHEL

* Tue Mar  3 2026 Paul Howarth <paul@city-fan.org> - 0.48-1
- Update to 0.48
  - Performance: Optimize hot paths in Clone.xs
  - Fix: Replace subtest with SKIP/bare blocks to avoid Test2 warnings
  - Fix: Don't require MGf_DUP flag for ext magic duplication
  - Fix: Lower MAX_DEPTH to 4000 to prevent SEGV on CPAN smokers
  - Fix t/10-deep_recursion.t for Windows
  - Fix C89 declaration-after-statement violations in Clone.xs
  - Fix deep recursion stack overflow on Windows
  - Fix cloning of Math::BigInt::GMP objects (GH#16)
  - Fix cloning of threads::shared data structures (GH#18)
  - Add thread safety test for Class::DBI-like patterns (GH#14)
  - Add comprehensive documentation with examples and limitations
  - Improve README.md structure and installation instructions
  - Add DBI + DBD::SQLite as recommended test dependencies
  - Fix weakened reference cloning via deferred weakening (GH#15)
  - Fix memory leak when cloning non-existent hash values (GH#42)
  - Fix segfault when cloning DBI database handles (GH#27)
  - Rewrite t/09-circular.t to fix SEGV on CPAN Testers (GH#54)
  - Replace static recursion_depth with stack parameter
  - Fix C++ style comments in Clone.xs for C89 portability
  - Fix memory leak in Clone.xs (GH#42)
  - Allow a MAX_DEPTH recursion of 32,000 calls (GH#19 aka CPAN RT#97525)
  - Rename tests with more readable names
  - Remove TODO from CoW test
- Use %%{make_build} and %%{make_install}

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.47-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.47-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Mon Jul 07 2025 Jitka Plesnikova <jplesnik@redhat.com> - 0.47-3
- Perl 5.42 rebuild

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.47-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Mon Aug 19 2024 Paul Howarth <paul@city-fan.org> - 0.47-1
- Update to 0.47
  - Stop using quote as package separator

* Thu Jul 18 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.46-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Mon Jun 10 2024 Jitka Plesnikova <jplesnik@redhat.com> - 0.46-7
- Perl 5.40 rebuild

* Fri Jan 26 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.46-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.46-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Thu Jul 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.46-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Tue Jul 11 2023 Jitka Plesnikova <jplesnik@redhat.com> - 0.46-3
- Perl 5.38 rebuild

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.46-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Wed Oct 19 2022 Paul Howarth <paul@city-fan.org> - 0.46-1
- Update to 0.46
  - Fix backwards compatibility with older perls
  - Bump MANIFEST to include extra tests
- Use SPDX-format license tag

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.45-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Tue May 31 2022 Jitka Plesnikova <jplesnik@redhat.com> - 0.45-8
- Perl 5.36 rebuild

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.45-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Thu Jul 22 2021 Fedora Release Engineering <releng@fedoraproject.org> - 0.45-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Fri May 21 2021 Jitka Plesnikova <jplesnik@redhat.com> - 0.45-5
- Perl 5.34 rebuild

* Wed Jan 27 2021 Fedora Release Engineering <releng@fedoraproject.org> - 0.45-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Tue Jul 28 2020 Fedora Release Engineering <releng@fedoraproject.org> - 0.45-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Tue Jun 23 2020 Jitka Plesnikova <jplesnik@redhat.com> - 0.45-2
- Perl 5.32 rebuild

* Fri Apr 24 2020 Paul Howarth <paul@city-fan.org> - 0.45-1
- Update to 0.45
  - Bump B::COW requirement to fix big-endian issue
- Re-enable tests

* Tue Apr 21 2020 Tom Callaway <spot@fedoraproject.org> - 0.44-1
- Update to 0.44
  - Support Perls with COW disabled
  - Bump B::COW requirement for testing
- Disable tests until B::COW is packaged

* Wed Jan 29 2020 Fedora Release Engineering <releng@fedoraproject.org> - 0.43-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Tue Jul 30 2019 Paul Howarth <paul@city-fan.org> - 0.43-1
- Update to 0.43
  - Fix an issue when cloning a NULL mg_ptr pointer

* Fri Jul 26 2019 Fedora Release Engineering <releng@fedoraproject.org> - 0.42-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Mon Jul 22 2019 Paul Howarth <paul@city-fan.org> - 0.42-1
- Update to 0.42
  - Make handling of mg_ptr safer
  - Change license wording on some test files to make the entire dist
    released under the same terms as Perl itself (GH#20)

* Fri May 31 2019 Jitka Plesnikova <jplesnik@redhat.com> - 0.41-3
- Perl 5.30 rebuild

* Fri Feb 01 2019 Fedora Release Engineering <releng@fedoraproject.org> - 0.41-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_30_Mass_Rebuild

* Fri Oct 26 2018 Paul Howarth <paul@city-fan.org> - 0.41-1
- Update to 0.41
  - Check the CowREFCNT of a COWed PV; this should fix some issues people have
    been having with 0.40 on DBD drives and DBIx::Class
  - Make buildtools files not executable

* Wed Oct 24 2018 Paul Howarth <paul@city-fan.org> - 0.40-1
- Update to 0.40
  - Reuse COWed PV when cloning (fixes CPAN RT#97535)
  - Extra protection against potential infinite loop
  - Improved tests

* Thu Oct  4 2018 Tom Callaway <spot@fedoraproject.org> - 0.39-9
- Remove non-free test files (bz1600131)

* Fri Jul 13 2018 Fedora Release Engineering <releng@fedoraproject.org> - 0.39-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_29_Mass_Rebuild

* Thu Jun 28 2018 Jitka Plesnikova <jplesnik@redhat.com> - 0.39-7
- Perl 5.28 rebuild

* Wed Mar  7 2018 Paul Howarth <paul@city-fan.org> - 0.39-6
- BR: gcc for build and perl(Storable) for optional test
- Simplify find command using -empty
- Drop legacy Group: tag
- Ship README file

* Thu Feb 08 2018 Fedora Release Engineering <releng@fedoraproject.org> - 0.39-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_28_Mass_Rebuild

* Thu Aug 03 2017 Fedora Release Engineering <releng@fedoraproject.org> - 0.39-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Binutils_Mass_Rebuild

* Thu Jul 27 2017 Fedora Release Engineering <releng@fedoraproject.org> - 0.39-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Mass_Rebuild

* Sun Jun 04 2017 Jitka Plesnikova <jplesnik@redhat.com> - 0.39-2
- Perl 5.26 rebuild

* Mon Apr 10 2017 Jitka Plesnikova <jplesnik@redhat.com> - 0.39-1
- 0.39 bump

* Sat Feb 11 2017 Fedora Release Engineering <releng@fedoraproject.org> - 0.38-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_26_Mass_Rebuild

* Sun May 15 2016 Jitka Plesnikova <jplesnik@redhat.com> - 0.38-5
- Perl 5.24 rebuild

* Thu Feb 04 2016 Fedora Release Engineering <releng@fedoraproject.org> - 0.38-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_24_Mass_Rebuild

* Thu Jun 18 2015 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.38-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_23_Mass_Rebuild

* Thu Jun 04 2015 Jitka Plesnikova <jplesnik@redhat.com> - 0.38-2
- Perl 5.22 rebuild

* Fri Mar 20 2015 Tom Callaway <spot@fedoraproject.org> - 0.38-1
- update to 0.38

* Wed Aug 27 2014 Jitka Plesnikova <jplesnik@redhat.com> - 0.36-4
- Perl 5.20 rebuild

* Sun Aug 17 2014 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.36-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_21_22_Mass_Rebuild

* Sat Jun 07 2014 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.36-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_21_Mass_Rebuild

* Mon Feb 03 2014 Petr Pisar <ppisar@redhat.com> - 0.36-1
- 0.36 bump

* Sat Aug 03 2013 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.34-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_20_Mass_Rebuild

* Thu Jul 18 2013 Petr Pisar <ppisar@redhat.com> - 0.34-4
- Perl 5.18 rebuild

* Mon Jun 24 2013 Jitka Plesnikova <jplesnik@redhat.com> - 0.34-3
- Update dependencies

* Thu Feb 14 2013 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.34-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_19_Mass_Rebuild

* Thu Jan 03 2013 Petr Šabata <contyk@redhat.com> - 0.34-1
- 0.34 bump for DBI 1.623
- Modernize the spec
- Update filters and Source URL

* Fri Jul 20 2012 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.31-11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_18_Mass_Rebuild

* Mon Jun 11 2012 Petr Pisar <ppisar@redhat.com> - 0.31-10
- Perl 5.16 rebuild
- Specify all dependencies

* Fri Jan 13 2012 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.31-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_17_Mass_Rebuild

* Mon Jun 20 2011 Marcela Mašláňová <mmaslano@redhat.com> - 0.31-8
- Perl mass rebuild

* Tue Feb 08 2011 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.31-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_15_Mass_Rebuild

* Wed Dec 15 2010 Marcela Maslanova <mmaslano@redhat.com> - 0.31-6
- 661697 rebuild for fixing problems with vendorach/lib

* Fri Apr 30 2010 Marcela Maslanova <mmaslano@redhat.com> - 0.31-5
- Mass rebuild with perl-5.12.0

* Fri Dec  4 2009 Stepan Kasal <skasal@redhat.com> - 0.31-4
- rebuild against perl 5.10.1

* Sat Jul 25 2009 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.31-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_12_Mass_Rebuild

* Sat May 23 2009 Chris Weyl <cweyl@alumni.drew.edu> - 0.31-2
- filter private Perl solibs from provides
- remove some executable bits -- keep rpmlint happy

* Fri Mar 13 2009 Tom "spot" Callaway <tcallawa@redhat.com> - 0.31-1
- update to 0.31

* Thu Feb 26 2009 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.28-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_11_Mass_Rebuild

* Wed Feb 27 2008 Tom "spot" Callaway <tcallawa@redhat.com> - 0.28-4
- Rebuild for perl 5.10 (again)

* Tue Feb 19 2008 Fedora Release Engineering <rel-eng@fedoraproject.org> - 0.28-3
- Autorebuild for GCC 4.3

* Fri Jan 11 2008 Tom "spot" Callaway <tcallawa@redhat.com> 0.28-2
- rebuild for new perl

* Wed Nov 28 2007 Tom "spot" Callaway <tcallawa@redhat.com> 0.28-1
- bump to 0.28

* Fri Aug 24 2007 Tom "spot" Callaway <tcallawa@redhat.com> 0.27-2
- license fix

* Fri Jul 27 2007 Tom "spot" Callaway <tcallawa@redhat.com> 0.27-1
- bump to 0.27

* Wed Jan 17 2007 Tom "spot" Callaway <tcallawa@redhat.com> 0.22-1
- bump to 0.22

* Fri Sep 15 2006 Tom "spot" Callaway <tcallawa@redhat.com> 0.20-2
- bump for fc6

* Fri Mar 31 2006 Tom "spot" Callaway <tcallawa@redhat.com> 0.20-1
- bump to 0.20
- new BR: perl-Taint-Runtime

* Tue Feb 28 2006 Tom "spot" Callaway <tcallawa@redhat.com> 0.18-3
- bump for FC-5

* Fri Jan  6 2006 Tom "spot" Callaway <tcallawa@redhat.com> 0.18-2
- don't pass optflags twice
- remove .bs files

* Thu Jan  5 2006 Tom "spot" Callaway <tcallawa@redhat.com> 0.18-1
- Initial package for Fedora Extras
