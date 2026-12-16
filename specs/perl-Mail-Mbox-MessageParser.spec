Summary:	A fast and simple mbox folder reader
Name:		perl-Mail-Mbox-MessageParser
Version:	1.5302
Release:	1%{?dist}
License:	GPL-2.0-only
URL:		https://metacpan.org/release/Mail-Mbox-MessageParser
Source0:	https://cpan.metacpan.org/modules/by-module/Mail/Mail-Mbox-MessageParser-%{version}.tar.gz
BuildArch:	noarch
# Module Build
BuildRequires:	coreutils
BuildRequires:	grep, gzip, bzip2, lzip >= 1.3, xz, /usr/bin/diff
BuildRequires:	make
BuildRequires:	perl-generators
BuildRequires:	perl-interpreter
BuildRequires:	perl(:VERSION) >= 5.10.0
BuildRequires:	perl(ExtUtils::MakeMaker) >= 6.76
# Module Runtime
BuildRequires:	perl(Carp)
BuildRequires:	perl(Cwd)
BuildRequires:	perl(Digest::MD5)
BuildRequires:	perl(File::Path) >= 2.08
BuildRequires:	perl(File::Spec)
BuildRequires:	perl(File::Temp)
BuildRequires:	perl(FileHandle)
BuildRequires:	perl(POSIX)
BuildRequires:	perl(Scalar::Util)
BuildRequires:	perl(Storable)
BuildRequires:	perl(strict)
BuildRequires:	perl(UNIVERSAL::isa)
BuildRequires:	perl(warnings)
# Test Suite
BuildRequires:	perl(Config)
BuildRequires:	perl(Exporter)
BuildRequires:	perl(File::Spec::Functions)
BuildRequires:	perl(lib)
BuildRequires:	perl(Test::More)
BuildRequires:	perl(vars)
# Dependencies
Requires:	grep, gzip, bzip2, lzip >= 1.3, xz, /usr/bin/diff
Requires:	perl(Cwd)
Requires:	perl(Digest::MD5)
Requires:	perl(File::Path) >= 2.08
Requires:	perl(File::Temp)
Requires:	perl(POSIX)
Requires:	perl(Storable)
Requires:	perl(UNIVERSAL::isa)

%description
This module reads the emails in an mbox mailbox one at a time, as fast as it
can. It splits the mailbox into emails, but doesn't parse the emails. It reads
mailboxes compressed with bzip2, gzip, lzip or xz, and mailboxes with DOS line
endings, and it keeps a multipart email whole when one of its parts has a
"From " line, such as a forwarded email.

There are two implementations, and new() picks one. The Perl implementation
parses the mailbox. The cache implementation uses the offset and length of each
email that the Perl implementation found the last time it read the mailbox, and
is about two and a half times as fast. See SETUP_CACHE(). A third
implementation, which used GNU grep to find the emails, is disabled.

%prep
%setup -q -n Mail-Mbox-MessageParser-%{version}

%build
perl Makefile.PL INSTALLDIRS=vendor NO_PACKLIST=1 NO_PERLLOCAL=1
%{make_build}

%install
%{make_install}
%{_fixperms} -c %{buildroot}

%check
make test

%files
%license LICENSE
%doc anonymize_mailbox Changes README.md
%{perl_vendorlib}/Mail/
%{_mandir}/man3/Mail::Mbox::MessageParser.3*
%{_mandir}/man3/Mail::Mbox::MessageParser::Cache.3*
%{_mandir}/man3/Mail::Mbox::MessageParser::Config.3*
%{_mandir}/man3/Mail::Mbox::MessageParser::Grep.3*
%{_mandir}/man3/Mail::Mbox::MessageParser::MetaInfo.3*
%{_mandir}/man3/Mail::Mbox::MessageParser::Perl.3*

%changelog
* Tue Dec 15 2026 Paul Howarth <paul@city-fan.org> - 1.5302-1
- Update to 1.5302
  - Read file handles directly and push characters back with perl's own ungetc
    on perl 5.10 and newer, instead of through FileHandle::Unget's tied handle;
    searching a 10 MB mailbox of small emails with grepmail takes about 13%%
    less time; FileHandle::Unget is now needed only on perls older than 5.10,
    and a FileHandle::Unget passed in still works
  - Load File::Temp and POSIX only when they are needed (for decompressing on
    Windows, writing the cache, and ending the decompression child); loading
    them took about 8 ms, which is 10-20%% of reading a 10 MB mailbox
  - Compile the patterns that depend on the line ending once, and check the
    buffer before the file handle in end_of_file
  - Look for the decompressors in the PATH with a few lines of our own instead
    of IPC::Cmd, which took about 25 ms to load; IPC::Cmd is no longer a
    prerequisite
  - Replace the Free Software Foundation's old postal address in LICENSE with
    its web addresses, as in the FSF's current license text

* Mon Dec 14 2026 Paul Howarth <paul@city-fan.org> - 1.5301-1
- Update to 1.5301
  - Move the TODO items to GitHub issues and remove the TODO file
  - Restyle the code: 120-column lines, separator comments, one module per
    "use" line, early returns, every object field set in the constructor, and
    comments without history
  - Fix the examples in the documentation, which used indirect object syntax
    and had a stray semicolon after "while"
  - Fix new() changing and blessing the caller's options hash, which made a
    second parser created with the same hash read the first one's file handle
  - Count the Content-Length of a multipart email that has no closing boundary
    from the start of the body, not the start of the email
  - When decompressing a file handle, end the child process that feeds the
    decompressor without running the program's END blocks, or returning into
    the program if the decompressor can't be run
  - Fix a mailbox that grows while it is read with a read_chunk_size of 0: the
    email being read was dropped
  - Return an error from new() when it gets neither a file name nor a file
    handle, and from SETUP_CACHE() when it gets no directory, instead of
    warning and going on with a stream of "uninitialized value" warnings
  - Drop the checks for Storable, which comes with perl, and list every module
    the code uses as a prerequisite
  - Modernize the tests: "use warnings", no indirect object syntax, spaces
    instead of tabs, and no checks for Storable
  - Remove parse_test.pl and announce.sample, leftovers from development and
    SourceForge announcements
  - Rewrite the description in the documentation, and add an ALTERNATIVES
    section comparing Email::Folder::Mbox, Mail::Box and Mail::MboxParser

* Tue Dec  8 2026 Paul Howarth <paul@city-fan.org> - 1.5300-1
- Update to 1.5300
  - Fix minimum perl version
  - Switch the build from Module::Install to plain ExtUtils::MakeMaker
  - The build no longer asks for program locations: the module finds bzip2,
    gzip, lzip and xz in the PATH, the first time it needs each one, using the
    PATH as it was when the module was loaded; to use specific programs, set
    MMMP_BZIP2, MMMP_GZIP, MMMP_LZIP or MMMP_XZ to their paths
  - Report bugs on GitHub Issues instead of RT
  - Move the POD, POD coverage and Perl::Critic checks to author tests in
    xt/author, and drop the compile test, so users no longer need Test::Compile
  - Add GitHub Actions CI for Linux (perl 5.8 to latest), macOS and Windows
  - Require perl 5.8.1, the oldest version modern CPAN tools support
  - Use plain version strings, which every toolchain can parse
  - Enable warnings in all modules
  - The tests no longer need File::Slurper or Text::Diff
  - Fix emails being merged when a "From " line started near the end of a 20000
    byte read chunk and continued into the next one. Long From lines, and any
    From line while reading the first email of a mailbox, were affected
    (CPAN RT#130862)
  - A message that says it is multipart but has no parts no longer swallows the
    emails after it when a later email uses the same boundary (CPAN RT#19817)
  - Test that reading the test mailboxes gives no warnings; the grep
    implementation, which gave thousands of warnings during the tests, has
    been disabled since 1.5002 (CPAN RT#13134)
  - Fix the Perl implementation slowing down badly on an email with a very long
    line; it searched the whole line again after every 20000 byte read chunk,
    so a 64 MB line took 10 seconds instead of a tenth of a second
  - Parse mailboxes of small emails about 40%% faster; the Perl implementation
    compiled its search patterns again for every email - it now compiles them
    once, and it also reads 64 KB at a time instead of 20000 bytes
  - Rename CHANGES to Changes in the standard format, with an author test to
    keep it that way
  - Release from CI: pushing a version tag tests, builds and, after approval,
    uploads to CPAN
  - Convert the README to Markdown (README.md) and refresh the install
    instructions and links
  - A multipart message without a closing boundary now ends at the next email
    - Before, the search for the closing boundary read the rest of the mailbox
      into memory, which stalled on very large mailboxes (perls before 5.20
      can't search more than 2 GB, so it could loop forever), and a later email
      with the same boundary took all the emails in between as part of this one
    - A part can still hold "From " lines, as long as one of the message's
      boundary lines comes within 1 MB of the first one (set
      $Mail::Mbox::MessageParser::Config{'max_multipart_lookahead'} to change
      this)
  - Fix emails being merged in a mailbox with DOS line endings when a read
    chunk ended between the "\r" and the "\n" of the line ending before a
    header's blank line
  - Ignore a cache made by a different version of the module, so that a fix to
    the parsing isn't hidden by an old cache
  - Keep using the cache for a mailbox that grew, and parse only the last
    cached email and the new data; the last email is parsed again because it
    may have been only partly written when it was cached, or the new data may
    continue it, for example with a blank line (before, any change to the
    mailbox meant parsing it all again)
  - To detect other changes to a mailbox, check that each cached email ends
    where the next one starts; if one doesn't, switch to the Perl
    implementation at that email, which caches it and the emails after it
  - Keep the cache in a directory, with a file for each mailbox, so that a
    run reads and writes only the cache of the mailboxes it uses; pass the
    directory to SETUP_CACHE as "directory" - a program that passes a cache
    file name ("file_name") gets a warning and no caching
  - Write a mailbox's cache file as soon as the mailbox has been read to the
    end, and drop its entry from memory; before, the cache of every mailbox
    stayed in memory until the program exited, and an interrupted run cached
    nothing
  - Write a cache file by writing a temporary file in the cache directory and
    renaming it into place, so that programs writing the same cache file at the
    same time can't corrupt it, and a reader never sees a partly written file
    (the last writer wins)
  - Remove $Mail::Mbox::MessageParser::UPDATING_CACHE; it was set while any
    mailbox was being cached, which didn't say which one
  - A folder reader that stops before the end of its mailbox no longer keeps
    the other mailboxes from using or updating their caches
  - Parse multipart emails about 3 times faster; the read buffer kept every
    email since the last time the search for the next email ran out of data,
    and for multipart emails it grew to megabytes; each multipart email also
    compiled the long "From " line pattern into a new pattern
- Use %%{make_build} and %%{make_install}

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-24
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-23
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-22
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-21
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-20
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Thu Jan 25 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-19
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-18
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Thu Jul 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-17
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-16
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-15
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Tue May 31 2022 Jitka Plesnikova <jplesnik@redhat.com> - 1.5111-14
- Perl 5.36 rebuild

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Thu Jul 22 2021 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-12
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Fri May 21 2021 Jitka Plesnikova <jplesnik@redhat.com> - 1.5111-11
- Perl 5.34 rebuild

* Wed Jan 27 2021 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Tue Jul 28 2020 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Tue Jun 23 2020 Jitka Plesnikova <jplesnik@redhat.com> - 1.5111-8
- Perl 5.32 rebuild

* Thu Jan 30 2020 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Fri Jul 26 2019 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Sat Jun 22 2019 Paul Howarth <paul@city-fan.org> - 1.5111-5
- Workaround for FTBFS with Test::Compile ≥ 2.0.0

* Fri May 31 2019 Jitka Plesnikova <jplesnik@redhat.com> - 1.5111-4
- Perl 5.30 rebuild

* Fri Feb 01 2019 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_30_Mass_Rebuild

* Fri Jul 13 2018 Fedora Release Engineering <releng@fedoraproject.org> - 1.5111-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_29_Mass_Rebuild

* Thu Jul 12 2018 Paul Howarth <paul@city-fan.org> - 1.5111-1
- Update to 1.5111
  - Ensure that temp file is created in temp dir
  - Fix Makefile.PL warning
  - Fix deleting of inc during release process
  - Better fix for AutomatedTester warning

* Mon Jul  9 2018 Paul Howarth <paul@city-fan.org> - 1.5110-1
- Update to 1.5110
  - Check in standard tests, including one that skips the compile check on
    Windows
  - Switch from File::Slurp to File::Slurper
  - Updating META.yml

* Wed Jul 04 2018 Petr Pisar <ppisar@redhat.com> - 1.5106-2
- Perl 5.28 rebuild

* Mon Jul  2 2018 Paul Howarth <paul@city-fan.org> - 1.5106-1
- Update to 1.5106
  - Add standard tests
  - Detect mailboxes that contain a mix of newline types; complain about it,
    but also allow the force option to continue processing
  - Avoid OO interface to File::Temp, which in some versions and on some
    operating systems, deletes the file when it is closed (CPAN RT#103835)
  - Fix compatibility issue with newer versions of perl, which remove "." from
    @INC (CPAN RT#121466)
- Simplify find command using -delete

* Thu Jun 28 2018 Jitka Plesnikova <jplesnik@redhat.com> - 1.5105-12
- Perl 5.28 rebuild

* Thu Feb 08 2018 Fedora Release Engineering <releng@fedoraproject.org> - 1.5105-11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_28_Mass_Rebuild

* Thu Jul 27 2017 Fedora Release Engineering <releng@fedoraproject.org> - 1.5105-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Mass_Rebuild

* Mon Jun 05 2017 Jitka Plesnikova <jplesnik@redhat.com> - 1.5105-9
- Perl 5.26 rebuild

* Wed May 17 2017 Jitka Plesnikova <jplesnik@redhat.com> - 1.5105-8
- Fix building on Perl without '.' in @INC

* Sat Feb 11 2017 Fedora Release Engineering <releng@fedoraproject.org> - 1.5105-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_26_Mass_Rebuild

* Sun May 15 2016 Jitka Plesnikova <jplesnik@redhat.com> - 1.5105-6
- Perl 5.24 rebuild

* Thu Feb 04 2016 Fedora Release Engineering <releng@fedoraproject.org> - 1.5105-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_24_Mass_Rebuild

* Tue Jan 26 2016 Paul Howarth <paul@city-fan.org> - 1.5105-4
- Prefer %%global over %%define
- Drop EL-5 build support as File::Path version is too old there

* Thu Jun 18 2015 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.5105-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_23_Mass_Rebuild

* Sat Jun 06 2015 Jitka Plesnikova <jplesnik@redhat.com> - 1.5105-2
- Perl 5.22 rebuild

* Sun May  3 2015 Paul Howarth <paul@city-fan.org> - 1.5105-1
- Update to 1.5105
  - Prevent CPAN from indexing private-lib

* Mon Apr 20 2015 Paul Howarth <paul@city-fan.org> - 1.5104-1
- Update to 1.5104
  - Add File::Path dependency for testing (CPAN RT#103482)
  - Don't install private Module::Install extension (CPAN RT#103482)
  - Clarify licensing terms
  - Move verbose testing to a private module, and implement it in a way that
    doesn't require editing the Makefile after it is generated
  - Require File::Slurp instead of including it, to avoid potential problems
    like this:
    http://www.cpantesters.org/cpan/report/86a0145a-e52b-11e4-a1d1-8536eb4f9f07
  - Improve the ability of the test suite to be run in parallel
  - Fix Windows test incompatibilities, such as:
    http://www.cpantesters.org/cpan/report/12187014-af8d-1014-92d8-fdf72a825c07
    http://www.cpantesters.org/cpan/report/12187014-af8d-1014-92d8-fdf72a825c07

* Mon Apr 13 2015 Paul Howarth <paul@city-fan.org> - 1.5102-1
- Update to 1.5102
  - Add a version check for lzip, to make sure the .lz file can be decompressed
    properly during testing
  - Fix warning about deleting nonexistent test cache
  - Enhance "make test TEST_VERBOSE=1" to dump debug information
  - Work around a POD-stripping bug that would cause module load to fail on
    some platforms (CPAN RT#103025)
  - Fix xz and lzip test skip for when tools are not installed
  - Enable verbose testing for CPAN-testers
  - Use proper temp dir instead of t/temp
  - Consolidate issue tracking at rt.cpan.org
- License changed to GPLv2
- Remove file installed by accident (CPAN RT#103482)

* Mon Mar 23 2015 Paul Howarth <paul@city-fan.org> - 1.5100-1
- Update to 1.5100
  - Moved code to github
  - Added xz support (CPAN RT#68286)
  - Added lzip support (http://sourceforge.net/p/grepmail/patches/8/)
  - Added POD test
  - Fixed hang in pure Perl implementation for a malformed mbox file scenario
  - Fixed $OLDSTDERR used only once warning (CPAN RT#58053)
  - Fixed enabling of warnings (CPAN RT#79898)
  - Fixed a division by zero error for malformed mbox files that start with a
    newline (CPAN RT#69469)
  - Fix bug in M::M::Perl documentation
  - Add more cache file validation
- Classify buildreqs by usage
- Add patch to fix build error (CPAN RT#103025)
- Use %%license where possible
- Drop %%defattr, redundant since rpm 4.4

* Wed Aug 27 2014 Jitka Plesnikova <jplesnik@redhat.com> - 1.5002-17
- Perl 5.20 rebuild

* Sat Jun 07 2014 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.5002-16
- Rebuilt for https://fedoraproject.org/wiki/Fedora_21_Mass_Rebuild

* Sat Aug 03 2013 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.5002-15
- Rebuilt for https://fedoraproject.org/wiki/Fedora_20_Mass_Rebuild

* Thu Jul 18 2013 Petr Pisar <ppisar@redhat.com> - 1.5002-14
- Perl 5.18 rebuild

* Thu Feb 14 2013 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.5002-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_19_Mass_Rebuild

* Fri Jul 20 2012 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.5002-12
- Rebuilt for https://fedoraproject.org/wiki/Fedora_18_Mass_Rebuild

* Wed Jun 13 2012 Petr Pisar <ppisar@redhat.com> - 1.5002-11
- Perl 5.16 rebuild

* Sat Jan  7 2012 Paul Howarth <paul@city-fan.org> - 1.5002-10
- Fedora 17 Mass Rebuild

* Tue Jun 28 2011 Paul Howarth <paul@city-fan.org> - 1.5002-9
- Fix provides filter to work with rpm 4.9 onwards
- Nobody else likes macros for commands

* Sun Jun 19 2011 Marcela Mašláňová <mmaslano@redhat.com> - 1.5002-8
- Perl mass rebuild

* Tue Feb 08 2011 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.5002-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_15_Mass_Rebuild

* Mon Dec 20 2010 Marcela Maslanova <mmaslano@redhat.com> - 1.5002-6
- Rebuild to fix problems with vendorarch/lib (#661697)

* Tue Jun  1 2010 Paul Howarth <paul@city-fan.org> 1.5002-5
- Fix used-only-once warning that breaks grepmail with perl 5.12.0

* Mon May 03 2010 Marcela Maslanova <mmaslano@redhat.com> - 1.5002-4
- Mass rebuild with perl-5.12.0

* Fri Feb 19 2010 Paul Howarth <paul@city-fan.org> 1.5002-3
- Fix versioned provides for perl modules
- Use %%{_fixperms} macro instead of our own %%{__chmod} incantation

* Mon Dec  7 2009 Stepan Kasal <skasal@redhat.com> 1.5002-2
- Rebuild against perl 5.10.1

* Wed Sep  2 2009 Paul Howarth <paul@city-fan.org> 1.5002-1 
- Update to 1.5002 
  - perl 5.10 patch upstreamed 
  - disable the grep interface, known to be buggy 
  - fix infinite loop in emails of less than 200 characters (CPAN RT#33493) 
  - update Makefile.PL for versions of Module::Install > 0.88 
  - instead of returning an error for an empty mailbox, a valid mailbox is 
    returned that immediately fails the end_of_mailbox check (CPAN RT#43665) 
  - fix missing "m" modifier issue exposed by Perl 5.10 (CPAN RT#33004) 
  - added some debugging information for the "cache data not validated" error 
  - fix an off-by-one error that could cause warnings about undefined values 
- BuildRequire perl(Test::More) and perl(Text::Diff) 

* Sun Jul 26 2009 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.5000-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_12_Mass_Rebuild

* Thu Feb 26 2009 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.5000-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_11_Mass_Rebuild

* Thu Nov 20 2008 Paul Howarth <paul@city-fan.org> 1.5000-6
- Project upstream has moved from Sourceforge to Google Code but Google Code
  site is content-free so use standard CPAN URLs instead

* Sat Feb  9 2008 Tom "spot" Callaway <tcallawa@redhat.com> 1.5000-5
- Fix for perl 5.10 (Andreas König)

* Thu Feb  7 2008 Tom "spot" Callaway <tcallawa@redhat.com> 1.5000-4
- Rebuild for new perl

* Mon Aug 13 2007 Paul Howarth <paul@city-fan.org> 1.5000-3
- Clarify license as GPL (unspecified version)

* Thu Mar  8 2007 Paul Howarth <paul@city-fan.org> 1.5000-2
- Buildrequire perl(ExtUtils::MakeMaker)

* Tue Feb 27 2007 Paul Howarth <paul@city-fan.org> 1.5000-1
- Update to 1.5000
- Fix argument order for find with -depth
- Permission fixes no longer needed in %%prep
- Buildreq various utils for running test suite

* Fri Aug 25 2006 Paul Howarth <paul@city-fan.org> 1.4005-1
- Update to 1.4005

* Wed Jul 12 2006 Paul Howarth <paul@city-fan.org> 1.4004-1
- Update to 1.4004

* Mon May 22 2006 Paul Howarth <paul@city-fan.org> 1.4003-1
- Update to 1.4003

* Thu Feb 16 2006 Paul Howarth <paul@city-fan.org> 1.4002-2
- Rebuild

* Fri Feb 10 2006 Paul Howarth <paul@city-fan.org> 1.4002-1
- Update to 1.4002
- Don't use macros in build-time command paths, hardcode them instead
- Add dependency on /usr/bin/diff
- Tzip support removed upstream

* Wed Oct 12 2005 Paul Howarth <paul@city-fan.org> 1.4001-1
- Fedora Extras submission
